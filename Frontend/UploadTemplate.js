import React, { useState } from "react";
import { Box, Typography, Button } from "@mui/material";

export default function UploadTemplate({ onSuccess }) {
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState("");

  const handleUpload = async () => {
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(
        "http://127.0.0.1:5000/template/upload/template",
        {
          method: "POST",
          body: formData
        }
      );

      const data = await response.json();

      if (response.ok) {
        setMessage("Upload successful!");
        onSuccess();
      } else {
        setMessage(data.error || "Upload failed.");
      }
    } catch (err) {
      setMessage("Server not reachable.");
    }
  };

  return (
    <Box>
      <Typography variant="h6" fontWeight={700} mb={2}>
        Upload Template
      </Typography>

      <input
        type="file"
        accept=".xlsx,.xls"
        onChange={(e) => setFile(e.target.files[0])}
      />

      <Box mt={2}>
        <Button
          variant="contained"
          disabled={!file}
          onClick={handleUpload}
          sx={{
            borderRadius: 4,
            px: 4,
            background: "linear-gradient(135deg,#22c55e,#6366f1)"
          }}
        >
          Upload
        </Button>
      </Box>

      {message && (
        <Typography mt={2} color="text.secondary">
          {message}
        </Typography>
      )}
    </Box>
  );
}