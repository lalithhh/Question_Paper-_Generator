import { Button } from "@mui/material";
import { useNavigate } from "react-router-dom";

export default function LogoutButton() {
  const navigate = useNavigate();

  const handleLogout = () => {
    localStorage.removeItem("qp_logged_in");
    localStorage.removeItem("qp_username");
    navigate("/");
    };


  return (
    <Button
      onClick={handleLogout}
      sx={{
        background: "linear-gradient(135deg, #ef4444, #f97316)",
        color: "white",
        fontWeight: 600,
        px: 3,
        borderRadius: 3,
        "&:hover": {
          background: "linear-gradient(135deg, #dc2626, #ea580c)",
        },
      }}
    >
      Logout
    </Button>
  );
}
