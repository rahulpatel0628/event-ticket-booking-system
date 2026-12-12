import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import SearchFilters from './SearchFilters'

const onSearch = vi.fn()

beforeEach(() => vi.resetAllMocks())

function setup() {
  const u = userEvent.setup()
  render(<SearchFilters onSearch={onSearch} />)
  return u
}

describe('SearchFilters', () => {
  it('submits trimmed text filters and omits empty ones', async () => {
    const u = setup()

    await u.type(screen.getByLabelText('Name'), '  rock  ')
    await u.type(screen.getByLabelText('Category'), 'concert')
    await u.click(screen.getByRole('button', { name: 'Search' }))

    expect(onSearch).toHaveBeenCalledWith({
      name: 'rock',
      category: 'concert',
    })
  })

  it('submits price bounds', async () => {
    const u = setup()

    await u.type(screen.getByLabelText('Min price'), '100')
    await u.type(screen.getByLabelText('Max price'), '500')
    await u.click(screen.getByRole('button', { name: 'Search' }))

    expect(onSearch).toHaveBeenCalledWith({ min_price: '100', max_price: '500' })
  })

  it('converts date bounds to ISO strings with a timezone', async () => {
    const u = setup()

    await u.type(screen.getByLabelText('From'), '2030-01-01T10:00')
    await u.click(screen.getByRole('button', { name: 'Search' }))

    const filters = onSearch.mock.calls[0][0]
    expect(filters.date_from).toBe(new Date('2030-01-01T10:00').toISOString())
    expect(filters.date_to).toBeUndefined()
  })

  it('submits an empty filter object when nothing is entered', async () => {
    const u = setup()

    await u.click(screen.getByRole('button', { name: 'Search' }))

    expect(onSearch).toHaveBeenCalledWith({})
  })

  it('rejects min price above max price without searching', async () => {
    const u = setup()

    await u.type(screen.getByLabelText('Min price'), '500')
    await u.type(screen.getByLabelText('Max price'), '100')
    await u.click(screen.getByRole('button', { name: 'Search' }))

    expect(
      await screen.findByText('Min price must not be above max price'),
    ).toBeInTheDocument()
    expect(onSearch).not.toHaveBeenCalled()
  })

  it('rejects a From date after the To date without searching', async () => {
    const u = setup()

    await u.type(screen.getByLabelText('From'), '2030-02-01T10:00')
    await u.type(screen.getByLabelText('To'), '2030-01-01T10:00')
    await u.click(screen.getByRole('button', { name: 'Search' }))

    expect(
      await screen.findByText('From date must not be after the To date'),
    ).toBeInTheDocument()
    expect(onSearch).not.toHaveBeenCalled()
  })

  it('rejects negative prices without searching', async () => {
    const u = setup()

    await u.type(screen.getByLabelText('Min price'), '-5')
    await u.click(screen.getByRole('button', { name: 'Search' }))

    expect(await screen.findByText('Prices cannot be negative')).toBeInTheDocument()
    expect(onSearch).not.toHaveBeenCalled()
  })

  it('clears the fields and searches with no filters', async () => {
    const u = setup()
    await u.type(screen.getByLabelText('Name'), 'rock')

    await u.click(screen.getByRole('button', { name: 'Clear' }))

    expect(screen.getByLabelText('Name')).toHaveValue('')
    expect(onSearch).toHaveBeenCalledWith({})
  })
})