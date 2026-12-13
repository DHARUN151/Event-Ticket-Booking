import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

/** One form component for both login and registration. */
export default function AuthPage({ mode }) {
  const isRegister = mode === "register";
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      if (isRegister) await register(form.name, form.email, form.password);
      else await login(form.email, form.password);
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto grid max-w-4xl gap-8 px-4 py-12 md:grid-cols-2 md:items-center">
      <div>
        <h1 className="text-4xl font-extrabold leading-tight md:text-5xl">
          {isRegister ? "Your seat is waiting." : "Welcome back."}
        </h1>
        <p className="mt-3 max-w-sm text-ink/70">
          {isRegister ? "Create an account to book tickets and manage your bookings in one place." : "Log in to see upcoming events and your bookings."}
        </p>
      </div>
      <form onSubmit={submit} className="rounded-2xl bg-white p-6 shadow-sm" aria-label={isRegister ? "Sign up" : "Log in"}>
        {isRegister && (
          <div className="mb-3">
            <label className="label" htmlFor="name">Full name</label>
            <input id="name" className="field" required value={form.name} onChange={set("name")} />
          </div>
        )}
        <div className="mb-3">
          <label className="label" htmlFor="email">Email</label>
          <input id="email" type="email" className="field" required value={form.email} onChange={set("email")} />
        </div>
        <div className="mb-4">
          <label className="label" htmlFor="password">Password</label>
          <input id="password" type="password" className="field" required minLength={isRegister ? 8 : 1} value={form.password} onChange={set("password")} />
          {isRegister && <p className="mt-1 text-xs text-sold">At least 8 characters.</p>}
        </div>
        {error && <p role="alert" className="mb-3 text-sm font-medium text-red-700">{error}</p>}
        <button className="btn-primary w-full" disabled={busy}>{busy ? "Please wait…" : isRegister ? "Create account" : "Log in"}</button>
        <p className="mt-4 text-center text-sm">
          {isRegister ? <>Already have an account? <Link className="font-bold text-stage" to="/login">Log in</Link></>
            : <>New here? <Link className="font-bold text-stage" to="/register">Create an account</Link></>}
        </p>
      </form>
    </div>
  );
}
