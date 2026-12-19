(() => {
  const btn = document.getElementById('copy')
  const field = document.getElementById('address')
  let timer
  btn.addEventListener('click', async () => {
    const url = document.querySelector('link[rel="canonical"]').href + (location.hash === '#by-ear' ? '#by-ear' : '')
    clearTimeout(timer)
    field.hidden = true
    try {
      await navigator.clipboard.writeText(url)
      btn.textContent = 'Link copied'
    } catch {
      field.value = url
      field.hidden = false
      field.focus()
      field.select()
      btn.textContent = 'Select link'
    }
    timer = setTimeout(() => { btn.textContent = 'Copy link' }, 2000)
  })
  addEventListener('hashchange', () => { field.hidden = true })
})()
