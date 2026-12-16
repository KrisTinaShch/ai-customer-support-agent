import { useRef, useState } from 'react'

import { confirmAgentAction, sendAgentMessage } from '../api/agent.js'
import ChatProductCard from './ChatProductCard.jsx'

function createMessage(role, content, options = {}) {
  return {
    id: crypto.randomUUID(),
    role,
    content,
    sources: options.sources ?? [],
    products: options.products ?? [],
    requiresConfirmation: options.requiresConfirmation ?? false,
    conversationId: options.conversationId ?? null,
  }
}

function ChatWidget({ language, text }) {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState([])
  const [message, setMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [pendingConversationId, setPendingConversationId] = useState(null)
  const messageListRef = useRef(null)

  const scrollToLatestMessage = () => {
    window.requestAnimationFrame(() => {
      const messageList = messageListRef.current

      if (messageList) {
        messageList.scrollTop = messageList.scrollHeight
      }
    })
  }

  const appendMessage = (nextMessage) => {
    setMessages((currentMessages) => [...currentMessages, nextMessage])
    scrollToLatestMessage()
  }

  const appendError = () => {
    appendMessage(createMessage('assistant', text.error))
  }

  const handleSubmit = async (event) => {
    event.preventDefault()

    const cleanedMessage = message.trim()

    if (!cleanedMessage || isLoading || pendingConversationId) return

    appendMessage(createMessage('user', cleanedMessage))
    setMessage('')
    setIsLoading(true)

    try {
      const response = await sendAgentMessage(cleanedMessage, language)

      appendMessage(
        createMessage('assistant', response.answer, {
          sources: response.sources,
          products: response.products,
          requiresConfirmation: response.requires_confirmation,
          conversationId: response.conversation_id,
        }),
      )

      if (response.requires_confirmation) {
        setPendingConversationId(response.conversation_id)
      }
    } catch {
      appendError()
    } finally {
      setIsLoading(false)
    }
  }

  const handleConfirmation = async (approved) => {
    if (!pendingConversationId || isLoading) return

    appendMessage(
      createMessage('user', approved ? text.approved : text.rejected),
    )
    setIsLoading(true)

    try {
      const response = await confirmAgentAction(pendingConversationId, approved)

      appendMessage(createMessage('assistant', response.answer))
      setPendingConversationId(null)
    } catch {
      appendError()
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className={`chat-widget ${isOpen ? 'is-open' : ''}`}>
      {isOpen && (
        <section className="chat-panel" role="dialog" aria-label={text.title}>
          <header className="chat-header">
            <div>
              <span className="chat-status-dot" aria-hidden="true" />
              <div>
                <strong>{text.title}</strong>
                <p>{text.status}</p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setIsOpen(false)}
              aria-label={text.close}
            >
              ×
            </button>
          </header>

          <div className="chat-messages" ref={messageListRef}>
            <article className="chat-message assistant-message">
              <span>{text.assistantLabel}</span>
              <p>{text.welcome}</p>
            </article>

            {messages.map((currentMessage) => (
              <article
                key={currentMessage.id}
                className={`chat-message ${currentMessage.role}-message ${
                  currentMessage.products.length > 0 ? 'has-products' : ''
                }`}
              >
                <span>
                  {currentMessage.role === 'assistant'
                    ? text.assistantLabel
                    : text.customerLabel}
                </span>
                <p>{currentMessage.content}</p>

                {currentMessage.products.length > 0 && (
                  <div className="chat-products">
                    {currentMessage.products.map((product) => (
                      <ChatProductCard
                        key={`${product.slug}-${product.language}`}
                        product={product}
                        language={language}
                        text={text}
                      />
                    ))}
                  </div>
                )}

                {currentMessage.sources.length > 0 && (
                  <details className="chat-sources">
                    <summary>
                      {text.sources} · {currentMessage.sources.length}
                    </summary>
                    <div>
                      {currentMessage.sources.map((source) => (
                        <article key={source.chunk_id}>
                          <strong>
                            [{source.position}] {source.document_title}
                          </strong>
                          {source.section_title && (
                            <span>{source.section_title}</span>
                          )}
                          <p>{source.content}</p>
                        </article>
                      ))}
                    </div>
                  </details>
                )}

                {currentMessage.requiresConfirmation &&
                  currentMessage.conversationId === pendingConversationId && (
                    <div className="chat-confirmation-actions">
                      <button
                        type="button"
                        onClick={() => handleConfirmation(true)}
                        disabled={isLoading}
                      >
                        {text.confirm}
                      </button>
                      <button
                        type="button"
                        onClick={() => handleConfirmation(false)}
                        disabled={isLoading}
                      >
                        {text.decline}
                      </button>
                    </div>
                  )}
              </article>
            ))}

            {isLoading && (
              <div className="chat-typing" aria-label={text.loading}>
                <span />
                <span />
                <span />
              </div>
            )}
          </div>

          <form className="chat-form" onSubmit={handleSubmit}>
            <label className="sr-only" htmlFor="support-message">
              {text.inputLabel}
            </label>
            <textarea
              id="support-message"
              rows="2"
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === 'Enter' && !event.shiftKey) {
                  handleSubmit(event)
                }
              }}
              placeholder={
                pendingConversationId
                  ? text.confirmationPlaceholder
                  : text.placeholder
              }
              disabled={isLoading || Boolean(pendingConversationId)}
            />
            <button
              type="submit"
              disabled={
                isLoading || Boolean(pendingConversationId) || !message.trim()
              }
              aria-label={text.send}
            >
              →
            </button>
          </form>
          <p className="chat-footer-note">{text.footerNote}</p>
        </section>
      )}

      <button
        className="chat-launcher"
        type="button"
        onClick={() => setIsOpen((currentValue) => !currentValue)}
        aria-label={isOpen ? text.close : text.open}
        aria-expanded={isOpen}
      >
        {isOpen ? '×' : 'AI'}
        {!isOpen && <span>{text.launcher}</span>}
      </button>
    </div>
  )
}

export default ChatWidget
