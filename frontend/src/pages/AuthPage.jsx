
import { useState } from "react";
import {
  Sparkles,
  Utensils,
  ShieldCheck,
  Clock,
  ArrowRight,
} from "lucide-react";

import { login, signup } from "../api/client";

const CITIES = [
  "Bengaluru",
  "Chennai",
  "Delhi",
  "Hyderabad",
  "Mumbai",
  "Pune",
];

const ALLERGENS = [
  "peanut",
  "tree_nut",
  "dairy",
  "egg",
  "gluten",
  "soy",
  "shellfish",
];

export default function AuthPage({ onLogin }) {
  const [isSignup, setIsSignup] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    city: "Bengaluru",
    address: "",
    diet: "veg",
    allergens: [],
    budget: 500,
  });

  function updateField(field, value) {
    setForm((previous) => ({
      ...previous,
      [field]: value,
    }));
  }

  function toggleAllergen(allergen) {
    setForm((previous) => ({
      ...previous,
      allergens: previous.allergens.includes(allergen)
        ? previous.allergens.filter(
            (item) => item !== allergen
          )
        : [...previous.allergens, allergen],
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setLoading(true);
    setError("");

    try {
      const result = isSignup
        ? await signup({
            ...form,
            budget: Number(form.budget),
          })
        : await login(form.email, form.password);

      const token = result.token || result.access_token;

      if (!token) {
        throw new Error("Authentication token not received");
      }

      await onLogin(token);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="auth-layout">

      <section className="auth-brand">

        <div className="brand-logo">
          <Sparkles size={30} />
          Twiggy Genie
        </div>

        <div className="brand-content">

          <span className="brand-tag">
            YOUR AI FOOD COMPANION
          </span>

          <h1>
            Good food.
            <br />
            Zero guesswork.
          </h1>

          <p>
            Tell Genie what you're craving.
            We'll help you discover meals that fit
            your taste, budget and dietary needs.
          </p>

          <div className="brand-feature">
            <Utensils />
            Personalized food discovery
          </div>

          <div className="brand-feature">
            <ShieldCheck />
            Dietary and allergen-aware ordering
          </div>

          <div className="brand-feature">
            <Clock />
            Delivery estimates and order tracking
          </div>

        </div>

        <div className="brand-footer">
          Powered by AI and Model Context Protocol
        </div>

      </section>

      <section className="auth-form-section">

        <div className="auth-card">

          <h2>
            {isSignup
              ? "Create your account"
              : "Welcome back!"}
          </h2>

          <p className="muted">
            {isSignup
              ? "Let's personalize your food experience."
              : "Sign in to discover your next favorite meal."}
          </p>

          <form onSubmit={handleSubmit}>

            {isSignup && (
              <label>
                Full name
                <input
                  required
                  value={form.name}
                  placeholder="Enter your name"
                  onChange={(e) =>
                    updateField("name", e.target.value)
                  }
                />
              </label>
            )}

            <label>
              Email address
              <input
                type="email"
                required
                value={form.email}
                placeholder="you@example.com"
                onChange={(e) =>
                  updateField("email", e.target.value)
                }
              />
            </label>

            <label>
              Password
              <input
                type="password"
                required
                minLength={isSignup ? 8 : undefined}
                value={form.password}
                placeholder="Enter your password"
                onChange={(e) =>
                  updateField("password", e.target.value)
                }
              />
            </label>

            {isSignup && (
              <>

                <div className="form-grid">

                  <label>
                    City
                    <select
                      value={form.city}
                      onChange={(e) =>
                        updateField("city", e.target.value)
                      }
                    >
                      {CITIES.map((city) => (
                        <option key={city}>{city}</option>
                      ))}
                    </select>
                  </label>

                  <label>
                    Dietary preference
                    <select
                      value={form.diet}
                      onChange={(e) =>
                        updateField("diet", e.target.value)
                      }
                    >
                      <option value="veg">Vegetarian</option>
                      <option value="nonveg">Non-vegetarian</option>
                      <option value="jain">Jain</option>
                      <option value="eggetarian">Eggetarian</option>
                    </select>
                  </label>

                </div>

                <label>
                  Delivery address
                  <textarea
                    required
                    rows={2}
                    value={form.address}
                    placeholder="Enter your delivery address"
                    onChange={(e) =>
                      updateField("address", e.target.value)
                    }
                  />
                </label>

                <label>
                  Preferred budget (₹)
                  <input
                    type="number"
                    min="1"
                    required
                    value={form.budget}
                    onChange={(e) =>
                      updateField("budget", e.target.value)
                    }
                  />
                </label>

                <div className="allergen-section">

                  <span>Allergens to avoid</span>

                  <div className="allergen-list">

                    {ALLERGENS.map((allergen) => (
                      <button
                        type="button"
                        key={allergen}
                        aria-pressed={
                          form.allergens.includes(allergen)
                        }
                        className={
                          form.allergens.includes(allergen)
                            ? "allergen-chip selected"
                            : "allergen-chip"
                        }
                        onClick={() =>
                          toggleAllergen(allergen)
                        }
                      >
                        {allergen.replaceAll("_", " ")}
                      </button>
                    ))}

                  </div>

                </div>

              </>
            )}

            {error && (
              <div className="error-message" role="alert">
                {error}
              </div>
            )}

            <button
              className="primary-button"
              type="submit"
              disabled={loading}
            >
              {loading
                ? "Please wait..."
                : isSignup
                  ? "Create account"
                  : "Sign in"}

              <ArrowRight size={18} />
            </button>

          </form>

          <p className="auth-switch">

            {isSignup
              ? "Already have an account?"
              : "New to Twiggy Genie?"}

            <button
              type="button"
              disabled={loading}
              onClick={() => {
                setIsSignup(!isSignup);
                setError("");
              }}
            >
              {isSignup ? "Sign in" : "Create account"}
            </button>

          </p>

        </div>

      </section>

    </main>
  );
}
