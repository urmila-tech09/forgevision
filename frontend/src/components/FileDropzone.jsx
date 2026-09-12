import { useRef, useState } from "react";

function FileDropzone({ onFileSelected }) {

  const inputRef = useRef(null);

  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);

  const handleFile = (selectedFile) => {

    if (!selectedFile) {
      return;
    }

    setFile(selectedFile);

    if (onFileSelected) {
      onFileSelected(selectedFile);
    }
  };

  const handleDrop = (event) => {

    event.preventDefault();

    setDragging(false);

    const droppedFile =
      event.dataTransfer.files[0];

    handleFile(droppedFile);
  };

  return (
    <div
      className={`dropzone ${
        dragging ? "dropzone-active" : ""
      }`}

      onClick={() =>
        inputRef.current?.click()
      }

      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}

      onDragLeave={() =>
        setDragging(false)
      }

      onDrop={handleDrop}
    >

      <input
        ref={inputRef}
        type="file"
        hidden
        accept=".pdf,.jpg,.jpeg,.png"
        onChange={(event) =>
          handleFile(event.target.files[0])
        }
      />

      <div className="upload-circle">
        ↑
      </div>

      {file ? (
        <>
          <h3>{file.name}</h3>

          <p>
            {(file.size / 1024 / 1024).toFixed(2)} MB
          </p>
        </>
      ) : (
        <>
          <h3>
            Drop your document here
          </h3>

          <p>
            or click to browse
          </p>

          <span>
            PDF, JPG or PNG
          </span>
        </>
      )}

    </div>
  );
}

export default FileDropzone;