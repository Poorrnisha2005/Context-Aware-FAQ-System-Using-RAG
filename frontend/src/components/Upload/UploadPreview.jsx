import React from "react";

const UploadPreview = ({ files, onRemove }) => {
    if (!files.length) return null;

    return (
        <div className="preview-box">
            <h3>Selected Files</h3>

            {files.map((file, index) => (
                <div key={index} className="preview-item">
                    <span>{file.name}</span>
                    <button onClick={() => onRemove(index)}>❌</button>
                </div>
            ))}
        </div>
    );
};

export default UploadPreview;