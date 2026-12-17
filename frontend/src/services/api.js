import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
  headers: {
    Accept: "application/json",
  },
  timeout: 120000,
});

export const getDocuments = async () => {
  const response = await api.get("/documents/");
  return response.data;
};

export const uploadDocument = async (
  file,
  chunkingStrategy = "recursive",
  onUploadProgress,
) => {
  const formData = new FormData();

  formData.append("file", file);
  formData.append("chunking_strategy", chunkingStrategy);

  const response = await api.post("/documents/upload", formData, {
    onUploadProgress: (progressEvent) => {
      if (onUploadProgress && progressEvent.total) {
        const percent = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total,
        );

        onUploadProgress(percent);
      }
    },
  });

  return response.data;
};

// Send a message to the AI assistant
export const sendChatMessage = async (message, sessionId = null) => {
  const response = await api.post("/chat/", {
    message,
    session_id: sessionId,
  });

  return response.data;
};

// Check backend health
export const checkBackendHealth = async () => {
  const response = await api.get("/health");
  return response.data;
};

export const getDashboardStats = async () => {
  const response = await api.get("/dashboard/stats");
  return response.data;
};

export const deleteDocument = async (documentId) => {
  const response = await api.delete(`/documents/${documentId}`);
  return response.data;
};

export const getBookings = async () => {
  const response = await api.get("/bookings/");
  return response.data;
};

export const cancelBooking = async (bookingId) => {
  const response = await api.patch(`/bookings/${bookingId}/cancel`);
  return response.data;
};

export default api;
