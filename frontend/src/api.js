const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.DEV ? "http://127.0.0.1:8001" : "/api");


export async function checkApiHealth() {
  // Calls the FastAPI health endpoint so the UI can show whether the backend is reachable.
  const response = await fetch(`${API_BASE_URL}/health`);

  if (!response.ok) {
    throw new Error("API health check failed.");
  }

  return response.json();
}


export async function askQuestion(question, topK) {
  // Sends the user's question to the FastAPI /ask endpoint for BM25 retrieval and LLM generation.
  const response = await fetch(`${API_BASE_URL}/ask`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      question,
      top_k: topK,
    }),
  });

  if (!response.ok) {
    throw new Error("The API could not answer the question.");
  }

  return response.json();
}
