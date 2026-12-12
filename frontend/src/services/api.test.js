import { api, ApiError } from './api'

function respond(status, body) {
  return Promise.resolve({
    ok: status >= 200 && status < 300,
    status,
    json: () =>
      body === undefined
        ? Promise.reject(new Error('no body'))
        : Promise.resolve(body),
  })
}

beforeEach(() => {
  vi.stubGlobal('fetch', vi.fn())
})

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('api client', () => {
  it('returns parsed JSON on success', async () => {
    fetch.mockReturnValue(respond(200, [{ id: 1 }]))

    const data = await api.get('/api/events')

    expect(data).toEqual([{ id: 1 }])
    const [url, init] = fetch.mock.calls[0]
    expect(url).toContain('/api/events')
    expect(init.method).toBe('GET')
  })

  it('sends a JSON body with a content type', async () => {
    fetch.mockReturnValue(respond(201, { id: 5 }))

    await api.post('/api/auth/register', { email: 'a@b.com' })

    const [, init] = fetch.mock.calls[0]
    expect(init.method).toBe('POST')
    expect(init.headers['Content-Type']).toBe('application/json')
    expect(init.body).toBe(JSON.stringify({ email: 'a@b.com' }))
  })

  it('attaches the bearer token when given', async () => {
    fetch.mockReturnValue(respond(200, {}))

    await api.get('/api/users/me', { token: 'abc' })

    expect(fetch.mock.calls[0][1].headers.Authorization).toBe('Bearer abc')
  })

  it('sends no Authorization header without a token', async () => {
    fetch.mockReturnValue(respond(200, {}))

    await api.get('/api/events')

    expect(fetch.mock.calls[0][1].headers.Authorization).toBeUndefined()
  })

  it('returns null for 204 No Content', async () => {
    fetch.mockReturnValue(respond(204))

    expect(await api.delete('/api/events/1', { token: 'abc' })).toBeNull()
  })

  it('turns a string detail into an ApiError with the status', async () => {
    fetch.mockReturnValue(respond(409, { detail: 'Email already registered' }))

    await expect(api.post('/api/auth/register', {})).rejects.toMatchObject({
      name: 'ApiError',
      message: 'Email already registered',
      status: 409,
    })
  })

  it('joins validation messages from a 422 detail array', async () => {
    fetch.mockReturnValue(
      respond(422, { detail: [{ msg: 'Field required' }, { msg: 'Too short' }] }),
    )

    await expect(api.post('/api/events', {})).rejects.toMatchObject({
      message: 'Field required; Too short',
      status: 422,
    })
  })

  it('uses a generic message when the error body is not JSON', async () => {
    fetch.mockReturnValue(respond(500))

    await expect(api.get('/api/events')).rejects.toMatchObject({
      message: 'Something went wrong',
      status: 500,
    })
  })

  it('reports a network failure as status 0', async () => {
    fetch.mockRejectedValue(new TypeError('Failed to fetch'))

    const promise = api.get('/api/events')

    await expect(promise).rejects.toBeInstanceOf(ApiError)
    await expect(promise).rejects.toMatchObject({ status: 0 })
  })

  it('encodes query params and skips empty ones', async () => {
    fetch.mockReturnValue(respond(200, []))

    await api.get('/api/events/search', {
      params: {
        name: 'rock',
        venue: '',
        category: undefined,
        date_from: '2030-01-01T00:00:00+00:00',
      },
    })

    const [url] = fetch.mock.calls[0]
    expect(url).toContain('name=rock')
    expect(url).toContain('date_from=2030-01-01T00%3A00%3A00%2B00%3A00')
    expect(url).not.toContain('venue')
    expect(url).not.toContain('category')
  })
})