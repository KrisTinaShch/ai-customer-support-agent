const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000'

async function parseAgentResponse(response) {
  if (!response.ok) {
    if (response.status === 409) {
      throw new Error('NO_PENDING_CONFIRMATION')
    }

    throw new Error('AGENT_REQUEST_FAILED')
  }

  return response.json()
}

export async function sendAgentMessage(message, language) {
  const response = await fetch(`${API_BASE_URL}/agent/messages`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      message: message.trim(),
      language,
    }),
  })

  return parseAgentResponse(response)
}

export async function confirmAgentAction(conversationId, approved) {
  const response = await fetch(`${API_BASE_URL}/agent/confirmations`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      conversation_id: conversationId,
      approved,
    }),
  })

  return parseAgentResponse(response)
}
