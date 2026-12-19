// Single place where the real backend is called. Swap this file to change the transport.
export async function nextStep(sessionId, currentAnswers) {
  const response = await fetch("/next-step", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, answers: currentAnswers }),
  });

  if (!response.ok) {
    throw new Error(`next-step failed with status ${response.status}`);
  }

  return response.json();
}

export async function generatePdf(sessionId, answers) {
  const response = await fetch("/generate-pdf", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, answers }),
  });

  if (!response.ok) {
    throw new Error(`generate-pdf failed with status ${response.status}`);
  }

  return response.json();
}
