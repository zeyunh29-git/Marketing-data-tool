import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../lib/api";

export default function LoginPage() {
  return (
    <div className="container">
      <h1>Login Disabled</h1>
      <p>Login is currently disabled. Please contact the administrator if you need access.</p>
    </div>
  );
}

