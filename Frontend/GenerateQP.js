import React, { useState, useEffect } from "react";
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  LinearProgress,
} from "@mui/material";
import LogoutButton from "./LogoutButton";

export default function GenerateQP() {
  const [numSets, setNumSets] = useState(1);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState("");
  const [downloadUrl, setDownloadUrl] = useState("");
  const [username, setUsername] = useState("");

  useEffect(() => {
    const storedUser = localStorage.getItem("username");

    if (!storedUser) {
      window.location.href = "/";
    } else {
      setUsername(storedUser);
    }
  }, []);

  const handleGenerate = async () => {
    if (!numSets || numSets < 1) {
      setStatus("Number of sets must be at least 1");
      return;
    }

    setLoading(true);
    setStatus("Generating question papers...");
    setDownloadUrl("");

    try {
      const res = await fetch(
        "http://127.0.0.1:5000/paper/generate-qp",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            num_sets: Number(numSets),
            verify_with_llm: true
          }),
        }
      );

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.error || "Generation failed");
      }

      const blob = await res.blob();
      const url = URL.createObjectURL(blob);

      setDownloadUrl(url);
      setStatus("Question papers generated successfully!");
    } catch (err) {
      setStatus(err.message || "Error while generating question papers");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box
      sx={{
        minHeight: "100vh",
        background:
          "linear-gradient(135deg, #22c55e, #14b8a6, #6366f1)",
        px: 5,
        py: 4,
      }}
    >
      <Box
        sx={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          mb: 4,
        }}
      >
        <Box>
          <Typography variant="h4" fontWeight={800} color="white">
            Generate Question Papers
          </Typography>
          <Typography sx={{ color: "#e0f2fe", fontSize: "0.95rem" }}>
            Logged in as {username}
          </Typography>
        </Box>
        <LogoutButton />
      </Box>

      <Paper
        sx={{
          maxWidth: 800,
          mx: "auto",
          p: 5,
          borderRadius: 5,
        }}
      >
        <Typography variant="h6" fontWeight={700} gutterBottom>
          Number of Sets
        </Typography>

        <TextField
          type="number"
          value={numSets}
          onChange={(e) =>
            setNumSets(parseInt(e.target.value, 10) || 1)
          }
          inputProps={{ min: 1 }}
          fullWidth
          sx={{ mb: 3 }}
        />

        <Button
          fullWidth
          size="large"
          sx={{
            py: 1.5,
            fontWeight: 600,
            borderRadius: 4,
            background:
              "linear-gradient(135deg,#22c55e,#6366f1)",
          }}
          variant="contained"
          onClick={handleGenerate}
          disabled={loading}
        >
          Generate Question Papers
        </Button>

        {loading && <LinearProgress sx={{ mt: 3 }} />}

        {status && (
          <Typography sx={{ mt: 2 }} color="text.secondary">
            {status}
          </Typography>
        )}

        {downloadUrl && (
          <Button
            fullWidth
            size="large"
            sx={{
              mt: 3,
              py: 1.5,
              fontWeight: 600,
              borderRadius: 4,
              background:
                "linear-gradient(135deg,#f59e0b,#ef4444)",
            }}
            variant="contained"
            href={downloadUrl}
            download={`QuestionPapers_${numSets}_Sets.zip`}
          >
            Download Question Papers
          </Button>
        )}
      </Paper>
    </Box>
  );
}