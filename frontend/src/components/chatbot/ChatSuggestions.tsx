import type { Suggestion } from './types'
export default function ChatSuggestions({ suggestions, disabled, onSelect }: { suggestions: Suggestion[]; disabled: boolean; onSelect: (s: Suggestion) => void }) {
  return <div className="chat-suggestions" aria-label="Respuestas sugeridas">{suggestions.map(s => <button type="button" key={s.selection_id} disabled={disabled} onClick={() => onSelect(s)}>{s.label}</button>)}</div>
}
