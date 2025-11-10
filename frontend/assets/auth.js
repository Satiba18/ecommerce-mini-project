// 🔐 Auto-refresh access token if expired
async function getValidToken() {
  let access = localStorage.getItem("access");
  const refresh = localStorage.getItem("refresh");

  // Verify access token validity
  const verifyRes = await fetch("http://127.0.0.1:8000/api/token/verify/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token: access })
  });

  if (verifyRes.status === 200) {
    return access; // still valid
  }

  // Refresh the token if expired
  const refreshRes = await fetch("http://127.0.0.1:8000/api/token/refresh/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh })
  });

  const data = await refreshRes.json();
  if (data.access) {
    localStorage.setItem("access", data.access);
    return data.access;
  } else {
    alert("Session expired! Please log in again.");
    window.location.href = "login.html";
  }
}
