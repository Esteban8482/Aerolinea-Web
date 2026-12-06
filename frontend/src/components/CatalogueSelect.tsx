import { useEffect, useId, useState } from 'react'
import { api } from '../api'

interface CatalogueOption {
  code: string
  label: string
}

interface Props {
  error?: string
  category: string
  label: string
  value: string
  onChange: (code: string) => void
}

export default function CatalogueSelect({ category, label, value, onChange, error: fieldError }: Props) {
  const id = useId()
  const [options, setOptions] = useState<CatalogueOption[]>([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    let active = true
    setLoading(true)
    setError('')
    api.get(`/reference/options/?category=${encodeURIComponent(category)}`)
      .then(data => {
        if (active) setOptions(data.results)
      })
      .catch(() => {
        if (active) setError('No se pudo cargar el catálogo.')
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => { active = false }
  }, [category])
  return (
    <div className="form-group">
      <label className="form-label" htmlFor={id}>{label}</label>
      <select
        id={id}
        className="form-select"
        value={value}
        onChange={event => onChange(event.target.value)}
        disabled={loading || Boolean(error) || options.length === 0}
        aria-busy={loading}
        aria-invalid={Boolean(fieldError)}
        aria-describedby={fieldError ? `${id}-error` : undefined}
      >
        <option value="">
          {loading ? 'Cargando…' : error || (options.length ? 'Selecciona una opción' : 'No hay opciones disponibles.')}
        </option>
        {options.map(option => (
          <option key={option.code} value={option.code}>{option.label}</option>
        ))}
      </select>
      {fieldError && <small className="field-error" id={`${id}-error`}>{fieldError}</small>}
      {error && <small role="alert">{error}</small>}
    </div>
  )
}
