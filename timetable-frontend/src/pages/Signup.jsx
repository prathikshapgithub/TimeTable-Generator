import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

function Signup() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: ""
  });

  const [errors, setErrors] = useState({});

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const validate = () => {
    let err = {};

    if (!form.name) {
      err.name = "Full name required";
    }

    if (!form.email) {
      err.email = "Email required";
    } else if (!/\S+@\S+\.\S+/.test(form.email)) {
      err.email = "Invalid email format";
    }

    if (!form.password) {
      err.password = "Password required";
    } else if (form.password.length < 6) {
      err.password = "Password must be at least 6 characters";
    }

    setErrors(err);
    return Object.keys(err).length === 0;
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (validate()) {
      const userData = {
        name: form.name,
        email: form.email
      };

      localStorage.setItem("user", JSON.stringify(userData));

      alert("Signup successful!");

      navigate("/timetable");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-black text-white">
      <div className="w-full max-w-md px-8">

        {/* Logo */}
        <div className="flex flex-col items-center mb-8">
          <div className="flex items-center gap-4 text-xl font-semibold">

            {/* Check Icon Box */}
            <div className="w-12 h-12 flex items-center justify-center rounded-xl border border-gray-700">
              <span className="text-white text-2xl">✓</span>
            </div>

            {/* Brand Name */}
            <span className="tracking-wide text-lg font-bold">
              EDU TIMETABLE
            </span>

          </div>

          <h2 className="text-2xl font-semibold mt-6">
            Create an account
          </h2>

          <p className="text-gray-400 text-sm mt-1 text-center">
            Enter your information to get started
          </p>
        </div>

        {/* Google Button */}
        <button className="w-full border border-gray-700 py-3 rounded-lg flex items-center justify-center gap-2 hover:bg-gray-900 transition">
          <span className="text-red-500 font-bold">G</span>
          Continue with Google
        </button>

        {/* Divider */}
        <div className="flex items-center my-6">
          <div className="flex-1 h-px bg-gray-700"></div>
          <span className="px-4 text-sm text-gray-400">
            OR CONTINUE WITH
          </span>
          <div className="flex-1 h-px bg-gray-700"></div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">

          <div>
            <label className="text-sm">Full Name</label>
            <input
              name="name"
              value={form.name}
              onChange={handleChange}
              placeholder="John Doe"
              className="w-full mt-1 px-4 py-3 bg-black border border-gray-700 rounded-lg focus:outline-none"
            />
            {errors.name && (
              <p className="text-red-400 text-sm mt-1">{errors.name}</p>
            )}
          </div>

          <div>
            <label className="text-sm">Email</label>
            <input
              name="email"
              value={form.email}
              onChange={handleChange}
              placeholder="name@example.com"
              className="w-full mt-1 px-4 py-3 bg-black border border-gray-700 rounded-lg focus:outline-none"
            />
            {errors.email && (
              <p className="text-red-400 text-sm mt-1">{errors.email}</p>
            )}
          </div>

          <div>
            <label className="text-sm">Password</label>
            <input
              name="password"
              type="password"
              value={form.password}
              onChange={handleChange}
              className="w-full mt-1 px-4 py-3 bg-black border border-gray-700 rounded-lg focus:outline-none"
            />
            {errors.password && (
              <p className="text-red-400 text-sm mt-1">{errors.password}</p>
            )}
          </div>

          <button className="w-full mt-4 py-3 bg-gray-200 text-black rounded-lg font-medium hover:bg-white transition">
            Sign Up
          </button>

        </form>

        <p className="text-center text-sm text-gray-400 mt-6">
          Already have an account?{" "}
          <Link to="/login" className="underline">
            Login
          </Link>
        </p>

      </div>
    </div>
  );
}

export default Signup;