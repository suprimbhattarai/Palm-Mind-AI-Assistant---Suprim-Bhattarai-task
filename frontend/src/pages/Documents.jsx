import { useCallback, useEffect, useRef, useState } from "react";

import {
  UploadCloud,
  FileText,
  File,
  CheckCircle2,
  AlertCircle,
  X,
  LoaderCircle,
  RefreshCw,
  Database,
  Trash2,
} from "lucide-react";

import { uploadDocument, getDocuments, deleteDocument } from "../services/api";

export default function Documents() {
  const fileInputRef = useRef(null);

  const [selectedFile, setSelectedFile] = useState(null);
  const [chunkingStrategy, setChunkingStrategy] = useState("recursive");
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);

  const [deletingId, setDeletingId] = useState(null);
  const [deleteError, setDeleteError] = useState("");

  // Document listing states
  const [documents, setDocuments] = useState([]);
  const [loadingDocuments, setLoadingDocuments] = useState(true);
  const [documentsError, setDocumentsError] = useState("");

  // Fetch documents from backend
  const loadDocuments = useCallback(async () => {
    setLoadingDocuments(true);
    setDocumentsError("");

    try {
      const data = await getDocuments();
      setDocuments(data);
    } catch (err) {
      console.error("Failed to load documents:", err);

      setDocumentsError(
        err.response?.data?.detail ||
          "Could not load documents. Please try again.",
      );
    } finally {
      setLoadingDocuments(false);
    }
  }, []);

  // Load documents when page opens
  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  // Select and validate file
  const selectFile = (file) => {
    setError("");
    setResult(null);

    if (!file) return;

    const extension = file.name.split(".").pop().toLowerCase();

    if (!["pdf", "txt"].includes(extension)) {
      setSelectedFile(null);
      setError("Only PDF and TXT files are supported.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setSelectedFile(null);
      setError("File size must not exceed 10 MB.");
      return;
    }

    if (file.size === 0) {
      setSelectedFile(null);
      setError("The selected file is empty.");
      return;
    }

    setSelectedFile(file);
  };

  const handleFileChange = (event) => {
    selectFile(event.target.files?.[0]);
    event.target.value = "";
  };

  // Upload document
  const handleUpload = async () => {
    if (!selectedFile || uploading) return;

    setUploading(true);
    setProgress(0);
    setError("");
    setResult(null);

    try {
      const data = await uploadDocument(
        selectedFile,
        chunkingStrategy,
        setProgress,
      );

      setResult(data);
      setSelectedFile(null);
      setProgress(100);

      await loadDocuments();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          err.message ||
          "Document upload failed. Please try again.",
      );
    } finally {
      setUploading(false);
    }
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setDragging(false);

    if (!uploading) {
      selectFile(event.dataTransfer.files?.[0]);
    }
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return "0 KB";

    if (bytes < 1024 * 1024) {
      return `${(bytes / 1024).toFixed(1)} KB`;
    }

    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  };

  const handleDelete = async (document) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${document.filename}"?\n\nThis will permanently remove its metadata and Qdrant vectors.`,
    );

    if (!confirmed) return;

    setDeletingId(document.id);
    setDeleteError("");

    try {
      await deleteDocument(document.id);

      await loadDocuments();
    } catch (err) {
      console.error("Document deletion failed:", err);

      setDeleteError(
        err.response?.data?.detail ||
          "Could not delete document. Please try again.",
      );
    } finally {
      setDeletingId(null);
    }
  };

  // Format upload date
  const formatDate = (date) => {
    if (!date) return "--";

    return new Date(date).toLocaleString();
  };

  return (
    <div className="page-content">
      {/* Page heading */}
      <div className="welcome-section">
        <div>
          <span className="eyebrow">KNOWLEDGE BASE</span>
          <h1>Documents</h1>
          <p>Upload and manage documents for your AI assistant.</p>
        </div>
      </div>

      {/* Upload panel */}
      <section className="panel upload-panel">
        <div className="upload-icon">
          <UploadCloud size={30} />
        </div>

        <h3>Upload your documents</h3>

        <p>PDF and TXT files supported. Maximum file size: 10 MB.</p>

        {/* Dropzone */}
        <div
          className={`document-dropzone ${dragging ? "dragging" : ""}`}
          onDragOver={(event) => {
            event.preventDefault();

            if (!uploading) {
              setDragging(true);
            }
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.txt,application/pdf,text/plain"
            hidden
            onChange={handleFileChange}
          />

          <FileText size={32} />

          <strong>Drag and drop your file here</strong>

          <span>or</span>

          <button
            type="button"
            className="secondary-button"
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
          >
            Browse files
          </button>
        </div>

        {/* Selected file */}
        {selectedFile && (
          <div className="selected-document">
            <div className="selected-file-info">
              <File size={22} />

              <div>
                <strong>{selectedFile.name}</strong>
                <span>{formatFileSize(selectedFile.size)}</span>
              </div>
            </div>

            <button
              type="button"
              className="icon-button"
              onClick={() => setSelectedFile(null)}
              disabled={uploading}
              aria-label="Remove selected file"
            >
              <X size={18} />
            </button>
          </div>
        )}

        {/* Chunking strategy */}
        <div className="chunking-control">
          <label htmlFor="chunking-strategy">Chunking strategy</label>

          <select
            id="chunking-strategy"
            value={chunkingStrategy}
            onChange={(event) => setChunkingStrategy(event.target.value)}
            disabled={uploading}
          >
            <option value="recursive">Recursive Character Chunking</option>

            <option value="fixed">Fixed-Size Chunking</option>
          </select>
        </div>

        {/* Upload progress */}
        {uploading && (
          <div className="upload-progress">
            <div className="progress-heading">
              <span>Uploading and processing document...</span>

              <strong>{progress}%</strong>
            </div>

            <div className="progress-track">
              <div
                className="progress-fill"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}

        {/* Upload error */}
        {error && (
          <div className="upload-message error-message">
            <AlertCircle size={19} />
            <span>{error}</span>
          </div>
        )}

        {/* Upload success */}
        {result && (
          <div className="upload-message success-message">
            <CheckCircle2 size={20} />

            <div>
              <strong>Document processed successfully!</strong>

              <span>
                {result.filename || result.file_name || "Your document"} has
                been uploaded and processed.
              </span>

              {result.id && <span>Document ID: {result.id}</span>}
            </div>
          </div>
        )}

        {/* Upload button */}
        <button
          type="button"
          className="primary-button upload-submit"
          onClick={handleUpload}
          disabled={!selectedFile || uploading}
        >
          {uploading ? (
            <>
              <LoaderCircle size={18} className="spinning" />
              Processing...
            </>
          ) : (
            <>
              <UploadCloud size={18} />
              Upload document
            </>
          )}
        </button>

        <div className="upload-info">
          <span>Supported formats: PDF, TXT</span>
          <span>Chunking: Fixed / Recursive</span>
        </div>
      </section>

      {/* Uploaded documents panel */}
      <section className="panel documents-list-panel">
        <div className="documents-list-heading">
          <div>
            <h3>Your documents</h3>

            <p>Documents stored in your knowledge base.</p>
          </div>

          <button
            type="button"
            className="secondary-button"
            onClick={loadDocuments}
            disabled={loadingDocuments}
          >
            <RefreshCw
              size={16}
              className={loadingDocuments ? "spinning" : ""}
            />
            Refresh
          </button>
        </div>

        {/* Document count */}
        {!loadingDocuments && !documentsError && (
          <div className="documents-count">
            {documents.length}{" "}
            {documents.length === 1 ? "document" : "documents"} uploaded
          </div>
        )}

        {/* Loading */}
        {loadingDocuments && (
          <div className="documents-empty">
            <LoaderCircle size={28} className="spinning" />
            <span>Loading documents...</span>
          </div>
        )}

        {/* Error */}
        {!loadingDocuments && documentsError && (
          <div className="upload-message error-message">
            <AlertCircle size={18} />
            <span>{documentsError}</span>
          </div>
        )}

        {/* Empty state */}
        {!loadingDocuments && !documentsError && documents.length === 0 && (
          <div className="documents-empty">
            <Database size={30} />

            <strong>No documents uploaded yet</strong>

            <span>Upload a PDF or TXT file to get started.</span>
          </div>
        )}

        {/* Documents table */}
        {!loadingDocuments && !documentsError && documents.length > 0 && (
          <div className="documents-table-wrapper">
            {deleteError && (
              <div className="upload-message error-message">
                <AlertCircle size={18} />
                <span>{deleteError}</span>
              </div>
            )}
            <table className="documents-table">
              <thead>
                <tr>
                  <th>Document</th>
                  <th>Type</th>
                  <th>Size</th>
                  <th>Chunks</th>
                  <th>Status</th>
                  <th>Uploaded</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                {documents.map((document) => (
                  <tr key={document.id}>
                    <td>
                      <div className="document-name-cell">
                        <FileText size={19} />

                        <span title={document.filename}>
                          {document.filename}
                        </span>
                      </div>
                    </td>

                    <td>{document.file_type.toUpperCase()}</td>

                    <td>{formatFileSize(document.file_size)}</td>

                    <td>{document.chunk_count}</td>

                    <td>
                      <span
                        className={`document-status ${
                          document.status === "processed"
                            ? "document-status-success"
                            : ""
                        }`}
                      >
                        {document.status}
                      </span>
                    </td>

                    <td>{formatDate(document.created_at)}</td>
                    <td>
                      <button
                        type="button"
                        className="icon-button delete-document-button"
                        onClick={() => handleDelete(document)}
                        disabled={deletingId === document.id}
                        title="Delete document"
                        aria-label={`Delete ${document.filename}`}
                      >
                        {deletingId === document.id ? (
                          <LoaderCircle size={17} className="spinning" />
                        ) : (
                          <Trash2 size={17} />
                        )}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
