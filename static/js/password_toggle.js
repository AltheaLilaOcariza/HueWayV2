document.addEventListener("click", (event) => {
  const btn = event.target.closest(".toggle-pw");
  if (!btn) return;

  const input = btn.closest(".field--password").querySelector("input");
  const eye = btn.querySelector(".icon-eye");
  const eyeOff = btn.querySelector(".icon-eye-off");

  const show = input.type === "password";
  input.type = show ? "text" : "password";
  eye.toggleAttribute("hidden", show);
  eyeOff.toggleAttribute("hidden", !show);
  btn.setAttribute("aria-pressed", show);
  btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
});