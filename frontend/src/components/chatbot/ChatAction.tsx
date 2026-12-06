import { Link } from 'react-router-dom'
import type { NavigationAction } from './types'
import { actionPath } from './navigation'
export default function ChatAction({ action, onNavigate }: { action: NavigationAction; onNavigate: () => void }) {
  return <Link className="chat-action" to={actionPath(action)} onClick={onNavigate}>{action.label}</Link>
}
