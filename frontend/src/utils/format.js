const priceFormat = new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
  })
  
  export function formatPrice(value) {
    return priceFormat.format(Number(value))
  }
  
  export function formatDate(value) {
    return new Date(value).toLocaleString(undefined, {
      dateStyle: 'medium',
      timeStyle: 'short',
    })
  }