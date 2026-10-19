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


/* Register Button */
document.addEventListener("input", () => {
  const p1 = document.querySelector('input[name="password1"]');
  const p2 = document.querySelector('input[name="password2"]');
  if (!p1 || !p2) return;
  p2.setCustomValidity(p1.value !== p2.value ? "Passwords do not match" : "");
});