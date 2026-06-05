import React, { useState, useEffect } from "react";
import {
  Box,
  Typography,
  Stack,
  Paper,
  Button,
} from "@mui/material";
import { useNavigate } from "react-router-dom";
import UploadQB from "./UploadQB";
import UploadTemplate from "./UploadTemplate";
import LogoutButton from "./LogoutButton";

export default function Dashboard() {
  const navigate = useNavigate();
  const [qbUploaded, setQbUploaded] = useState(false);
  const [templateUploaded, setTemplateUploaded] = useState(false);
  const [username, setUsername] = useState("");

  useEffect(() => {
  const storedUser = localStorage.getItem("username");
    if (!storedUser) {
      navigate("/");   // redirect to login if not logged in
    } else {
      setUsername(storedUser);
    }
  }, [navigate]);

  const canGenerate = qbUploaded && templateUploaded;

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
            QP Generator Dashboard
          </Typography>
          <Typography sx={{ color: "#e0f2fe", fontSize: "0.95rem" }}>
            Welcome, {username}
          </Typography>
        </Box>

        <LogoutButton />
      </Box>

      <Stack spacing={4} sx={{ maxWidth: 1100, mx: "auto" }}>
        <Paper sx={{ p: 4, borderRadius: 4 }}>
          <UploadQB onSuccess={() => setQbUploaded(true)} />
        </Paper>

        <Paper sx={{ p: 4, borderRadius: 4 }}>
          <UploadTemplate onSuccess={() => setTemplateUploaded(true)} />
        </Paper>

        <Paper sx={{ p: 4, borderRadius: 4, textAlign: "center" }}>
          <Typography variant="h6" fontWeight={700} gutterBottom>
            Generate Question Papers
          </Typography>

          <Typography color="text.secondary" sx={{ mb: 3 }}>
            Upload both Question Bank and Template to proceed
          </Typography>

          <Button
            size="large"
            disabled={!canGenerate}
            sx={{
              px: 5,
              py: 1.5,
              fontWeight: 600,
              borderRadius: 4,
              background: canGenerate
                ? "linear-gradient(135deg,#22c55e,#6366f1)"
                : "#9ca3af",
            }}
            variant="contained"
            onClick={() => navigate("/generate")}
          >
            Go to Generate Page
          </Button>
        </Paper>
      </Stack>
    </Box>
  );
}