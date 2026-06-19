import { useState, useEffect, useRef } from 'react';
import './Sidebar.css';

export default function Sidebar({
  conversations,
  currentConversationId,
  onSelectConversation,
  onNewConversation,
  onDeleteConversation,
  onRenameConversation,
}) {
  const [editingId, setEditingId] = useState(null);
  const [draft, setDraft] = useState('');
  const editInputRef = useRef(null);

  useEffect(() => {
    if (editingId && editInputRef.current) {
      editInputRef.current.focus();
      editInputRef.current.select();
    }
  }, [editingId]);

  const startEditing = (conv) => {
    setEditingId(conv.id);
    setDraft(conv.title || 'New Conversation');
  };

  const commitEditing = () => {
    if (editingId) {
      const value = draft.trim();
      if (value) onRenameConversation(editingId, value);
    }
    setEditingId(null);
    setDraft('');
  };

  const cancelEditing = () => {
    setEditingId(null);
    setDraft('');
  };

  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <h1>LLM Council</h1>
        <button className="new-conversation-btn" onClick={onNewConversation}>
          + New Conversation
        </button>
      </div>

      <div className="conversation-list">
        {conversations.length === 0 ? (
          <div className="no-conversations">No conversations yet</div>
        ) : (
          conversations.map((conv) => (
            <div
              key={conv.id}
              className={`conversation-item ${
                conv.id === currentConversationId ? 'active' : ''
              }`}
              onClick={() => editingId !== conv.id && onSelectConversation(conv.id)}
            >
              <div className="conversation-info">
                {editingId === conv.id ? (
                  <input
                    ref={editInputRef}
                    className="rename-input"
                    value={draft}
                    onChange={(e) => setDraft(e.target.value)}
                    onClick={(e) => e.stopPropagation()}
                    onBlur={commitEditing}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault();
                        commitEditing();
                      } else if (e.key === 'Escape') {
                        cancelEditing();
                      }
                    }}
                  />
                ) : (
                  <>
                    <div className="conversation-title">
                      {conv.title || 'New Conversation'}
                    </div>
                    <div className="conversation-meta">
                      {conv.message_count} messages
                    </div>
                  </>
                )}
              </div>

              {editingId !== conv.id && (
                <div className="conversation-actions">
                  <button
                    className="conversation-action-btn"
                    title="Rename conversation"
                    aria-label="Rename conversation"
                    onClick={(e) => {
                      e.stopPropagation();
                      startEditing(conv);
                    }}
                  >
                    ✏️
                  </button>
                  <button
                    className="conversation-action-btn"
                    title="Delete conversation"
                    aria-label="Delete conversation"
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeleteConversation(conv.id);
                    }}
                  >
                    🗑
                  </button>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
