import { useState } from 'react'

const EMPTY = {
  name: '',
  venue: '',
  category: '',
  from: '',
  to: '',
  minPrice: '',
  maxPrice: '',
}

const inputClass =
  'w-full rounded-md border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500'

function validate(values) {
  const errors = []
  const min = values.minPrice === '' ? null : Number(values.minPrice)
  const max = values.maxPrice === '' ? null : Number(values.maxPrice)

  if ((min !== null && min < 0) || (max !== null && max < 0)) {
    errors.push('Prices cannot be negative')
  } else if (min !== null && max !== null && min > max) {
    errors.push('Min price must not be above max price')
  }
  if (values.from && values.to && new Date(values.from) > new Date(values.to)) {
    errors.push('From date must not be after the To date')
  }
  return errors
}

function toFilters(values) {
  const filters = {}
  if (values.name.trim()) filters.name = values.name.trim()
  if (values.venue.trim()) filters.venue = values.venue.trim()
  if (values.category.trim()) filters.category = values.category.trim()
  if (values.from) filters.date_from = new Date(values.from).toISOString()
  if (values.to) filters.date_to = new Date(values.to).toISOString()
  if (values.minPrice !== '') filters.min_price = values.minPrice
  if (values.maxPrice !== '') filters.max_price = values.maxPrice
  return filters
}

function Field({ id, label, ...props }) {
  return (
    <div>
      <label htmlFor={id} className="mb-1 block text-sm font-medium text-slate-700">
        {label}
      </label>
      <input id={id} className={inputClass} {...props} />
    </div>
  )
}

export default function SearchFilters({ onSearch }) {
  const [values, setValues] = useState(EMPTY)
  const [errors, setErrors] = useState([])

  function handleChange(event) {
    setValues((current) => ({ ...current, [event.target.name]: event.target.value }))
  }

  function handleSubmit(event) {
    event.preventDefault()
    const found = validate(values)
    setErrors(found)
    if (found.length > 0) return
    onSearch(toFilters(values))
  }

  function handleClear() {
    setValues(EMPTY)
    setErrors([])
    onSearch({})
  }

  return (
    <form
      onSubmit={handleSubmit}
      noValidate
      aria-label="Search events"
      className="mb-6 rounded-lg border border-slate-200 bg-white p-4 shadow-sm"
    >
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Field id="f-name" name="name" label="Name" value={values.name} onChange={handleChange} />
        <Field id="f-venue" name="venue" label="Venue" value={values.venue} onChange={handleChange} />
        <Field
          id="f-category"
          name="category"
          label="Category"
          value={values.category}
          onChange={handleChange}
        />
        <Field
          id="f-from"
          name="from"
          type="datetime-local"
          label="From"
          value={values.from}
          onChange={handleChange}
        />
        <Field
          id="f-to"
          name="to"
          type="datetime-local"
          label="To"
          value={values.to}
          onChange={handleChange}
        />
        <Field
          id="f-min"
          name="minPrice"
          type="number"
          min="0"
          step="0.01"
          label="Min price"
          value={values.minPrice}
          onChange={handleChange}
        />
        <Field
          id="f-max"
          name="maxPrice"
          type="number"
          min="0"
          step="0.01"
          label="Max price"
          value={values.maxPrice}
          onChange={handleChange}
        />
      </div>

      {errors.length > 0 && (
        <ul className="mt-3 space-y-1 text-sm text-red-600">
          {errors.map((message) => (
            <li key={message}>{message}</li>
          ))}
        </ul>
      )}

      <div className="mt-4 flex gap-2">
        <button
          type="submit"
          className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700"
        >
          Search
        </button>
        <button
          type="button"
          onClick={handleClear}
          className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
        >
          Clear
        </button>
      </div>
    </form>
  )
}