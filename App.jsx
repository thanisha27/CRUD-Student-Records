import { useEffect, useState } from "react";
import "./App.css";

const API = "http://localhost:5000/api/students";

export default function App() {
  const [students, setStudents] = useState([]);
  const [form, setForm] = useState({ name: "", email: "", age: "", course: "" });
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(false);

  const fetchStudents = async () => {
    setLoading(true);
    const res = await fetch(API);
    const data = await res.json();
    setStudents(data);
    setLoading(false);
  };

  useEffect(() => { fetchStudents(); }, []);

  const handleChange = e =>
    setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async e => {
    e.preventDefault();
    const method = editingId ? "PUT" : "POST";
    const url = editingId ? `${API}/${editingId}` : API;
    await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form),
    });
    setForm({ name: "", email: "", age: "", course: "" });
    setEditingId(null);
    fetchStudents();
  };

  const handleEdit = s => {
    setForm({ name: s.name, email: s.email, age: s.age || "", course: s.course || "" });
    setEditingId(s._id);
  };

  const handleDelete = async id => {
    if (window.confirm("Delete this student?")) {
      await fetch(`${API}/${id}`, { method: "DELETE" });
      fetchStudents();
    }
  };

  return (
    <div className="container">
      <h1>🎓 STUDENT RECORDS </h1>

      <form onSubmit={handleSubmit} className="form">
        <input name="name" value={form.name} onChange={handleChange} placeholder="Name" required />
        <input name="email" value={form.email} onChange={handleChange} placeholder="Email" required />
        <input name="age" value={form.age} onChange={handleChange} placeholder="Age" type="number" />
        <input name="course" value={form.course} onChange={handleChange} placeholder="Course" />
        <button type="submit">{editingId ? "Update" : "Add"}</button>
      </form>

      {loading ? <p>Loading...</p> :
        <table>
          <thead>
            <tr><th>Name</th><th>Email</th><th>Age</th><th>Course</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {students.map(s => (
              <tr key={s._id}>
                <td>{s.name}</td>
                <td>{s.email}</td>
                <td>{s.age || "-"}</td>
                <td>{s.course || "-"}</td>
                <td>
                  <button onClick={() => handleEdit(s)}>✏️</button>
                  <button onClick={() => handleDelete(s._id)}>🗑️</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>}
    </div>
  );
}
