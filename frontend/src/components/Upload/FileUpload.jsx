import { useState, useRef, useCallback } from "react";
import axios from "axios";

const FileUpload = () => {
    const [file, setFile] = useState(null);
    const [dragOver, setDragOver] = useState(false);
    const [uploadStatus, setUploadStatus] = useState(null); // null | 'analyzing' | 'success' | 'error'
    const [statusMessage, setStatusMessage] = useState("");
    const [chunksProcessed, setChunksProcessed] = useState(0);
    const fileInputRef = useRef(null);

    const acceptedTypes = [".pdf", ".txt", ".docx"];

    const isValidFile = (f) => {
        return acceptedTypes.some((ext) => f.name.toLowerCase().endsWith(ext));
    };

    const formatFileSize = (bytes) => {
        if (bytes < 1024) return bytes + " B";
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
        return (bytes / (1024 * 1024)).toFixed(1) + " MB";
    };

    const handleFile = (f) => {
        if (!isValidFile(f)) {
            setUploadStatus("error");
            setStatusMessage("Invalid file type. Please upload PDF, TXT, or DOCX.");
            return;
        }
        setFile(f);
        setUploadStatus(null);
        setStatusMessage("");
    };

    // Drag & Drop handlers
    const handleDragOver = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragOver(true);
    }, []);

    const handleDragLeave = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragOver(false);
    }, []);

    const handleDrop = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragOver(false);
        const droppedFile = e.dataTransfer.files[0];
        if (droppedFile) handleFile(droppedFile);
    }, []);

    const handleFileSelect = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) handleFile(selectedFile);
    };

    const handleUpload = async () => {
        if (!file) return;

        setUploadStatus("analyzing");
        setStatusMessage("Analyzing document structure...");

        const formData = new FormData();
        formData.append("file", file);

        try {
            const res = await axios.post("http://localhost:8000/upload", formData);
            setUploadStatus("success");
            setChunksProcessed(res.data.chunks_processed || 0);
            setStatusMessage(
                `Document processed successfully! ${res.data.chunks_processed || 0} text chunks indexed.`
            );
        } catch (error) {
            console.error(error);
            setUploadStatus("error");
            setStatusMessage(
                error.response?.data?.detail || "Upload failed. Please try again."
            );
        }
    };

    const removeFile = () => {
        setFile(null);
        setUploadStatus(null);
        setStatusMessage("");
        if (fileInputRef.current) fileInputRef.current.value = "";
    };

    return (
        <div className="card upload-panel">
            <div className="card-header">
                <div className="card-header-icon upload-icon-bg">📁</div>
                <div>
                    <h2>Upload Document</h2>
                    <p>Drop your file to start analyzing</p>
                </div>
            </div>

            <div className="upload-body">
                {/* Drop Zone */}
                <div
                    className={`drop-zone ${dragOver ? "drag-over" : ""}`}
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                    onDrop={handleDrop}
                    onClick={() => fileInputRef.current?.click()}
                >
                    <div className="drop-zone-content">
                        <div className="drop-icon">📄</div>
                        <p className="drop-text-main">
                            Drag & drop your file here, or <span>browse</span>
                        </p>
                        <p className="drop-text-sub">
                            Supports PDF, TXT, and DOCX formats
                        </p>
                    </div>
                </div>

                <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf,.txt,.docx"
                    onChange={handleFileSelect}
                    style={{ display: "none" }}
                />

                {/* File Preview */}
                {file && (
                    <div className="file-preview">
                        <div className="file-preview-icon">
                            {file.name.endsWith(".pdf")
                                ? "📕"
                                : file.name.endsWith(".docx")
                                ? "📘"
                                : "📝"}
                        </div>
                        <div className="file-preview-info">
                            <div className="file-preview-name">{file.name}</div>
                            <div className="file-preview-size">
                                {formatFileSize(file.size)}
                            </div>
                        </div>
                        <button
                            className="file-remove-btn"
                            onClick={(e) => {
                                e.stopPropagation();
                                removeFile();
                            }}
                        >
                            ✕
                        </button>
                    </div>
                )}

                {/* Upload Button */}
                {file && uploadStatus !== "success" && (
                    <button
                        className="upload-btn"
                        onClick={handleUpload}
                        disabled={uploadStatus === "analyzing"}
                    >
                        {uploadStatus === "analyzing" ? (
                            <>
                                <div className="progress-ring"></div>
                                Analyzing...
                            </>
                        ) : (
                            <>🚀 Upload & Analyze</>
                        )}
                    </button>
                )}

                {/* Status Messages */}
                {uploadStatus && (
                    <div className={`upload-status ${uploadStatus}`}>
                        {uploadStatus === "analyzing" && (
                            <div className="analyzing-indicator">
                                <div className="analyzing-dots">
                                    <span></span>
                                    <span></span>
                                    <span></span>
                                </div>
                                <span>{statusMessage}</span>
                            </div>
                        )}
                        {uploadStatus === "success" && (
                            <span>✅ {statusMessage}</span>
                        )}
                        {uploadStatus === "error" && (
                            <span>❌ {statusMessage}</span>
                        )}
                    </div>
                )}

                {/* Supported Formats */}
                <div className="supported-formats">
                    <span className="format-tag">.pdf</span>
                    <span className="format-tag">.txt</span>
                    <span className="format-tag">.docx</span>
                </div>
            </div>
        </div>
    );
};

export default FileUpload;