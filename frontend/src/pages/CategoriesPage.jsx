import { useState, useEffect } from 'react';
import { categoriesAPI } from '../api/client';

const PRESET_COLORS = ['#6366f1', '#a855f7', '#ec4899', '#f59e0b', '#22c55e', '#06b6d4', '#f97316', '#ef4444'];

export default function CategoriesPage() {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingCategory, setEditingCategory] = useState(null);
  const [form, setForm] = useState({ name: '', color: '#6366f1' });
  const [toast, setToast] = useState(null);

  useEffect(() => {
    loadCategories();
  }, []);

  const loadCategories = async () => {
    setLoading(true);
    try {
      const { data } = await categoriesAPI.list();
      setCategories(data);
    } catch (err) {
      showToast('Failed to load categories', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingCategory) {
        await categoriesAPI.update(editingCategory.id, form);
        showToast('Category updated');
      } else {
        await categoriesAPI.create(form);
        showToast('Category created');
      }
      closeModal();
      loadCategories();
    } catch (err) {
      showToast(err.response?.data?.message || 'Failed to save category', 'error');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this category?')) return;
    try {
      await categoriesAPI.delete(id);
      showToast('Category deleted');
      loadCategories();
    } catch (err) {
      showToast(err.response?.data?.message || 'Cannot delete category', 'error');
    }
  };

  const openCreate = () => {
    setEditingCategory(null);
    setForm({ name: '', color: '#6366f1' });
    setShowModal(true);
  };

  const openEdit = (cat) => {
    setEditingCategory(cat);
    setForm({ name: cat.name, color: cat.color });
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setEditingCategory(null);
  };

  const showToast = (message, type = 'success') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3000);
  };

  if (loading && categories.length === 0) {
    return <div className="loading-spinner"><div className="spinner" /></div>;
  }

  return (
    <div>
      <div className="page-header">
        <h1>Categories</h1>
        <button className="btn btn-primary" onClick={openCreate}>+ Add Category</button>
      </div>

      {categories.length > 0 ? (
        <div className="category-grid">
          {categories.map((cat) => (
            <div key={cat.id} className="card category-card">
              <div className="category-color-block" style={{ background: cat.color }} />
              <div className="category-info">
                <div className="category-name">{cat.name}</div>
              </div>
              <div className="category-actions">
                <button className="btn btn-secondary btn-sm" onClick={() => openEdit(cat)}>Edit</button>
                <button className="btn btn-danger btn-sm" onClick={() => handleDelete(cat.id)}>×</button>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="card empty-state">
          <div className="empty-icon">🏷️</div>
          <h3>No categories yet</h3>
          <p>Create categories like "Food", "Transport", "Entertainment" to organize your expenses.</p>
        </div>
      )}

      {/* Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>{editingCategory ? 'Edit Category' : 'New Category'}</h3>
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label htmlFor="cat-name">Name</label>
                <input id="cat-name" type="text" className="form-input" placeholder="e.g., Groceries" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required maxLength={100} />
              </div>
              <div className="form-group">
                <label>Color</label>
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                  {PRESET_COLORS.map((c) => (
                    <button
                      key={c}
                      type="button"
                      onClick={() => setForm({ ...form, color: c })}
                      style={{
                        width: 32, height: 32, borderRadius: '50%', background: c, border: form.color === c ? '3px solid white' : '3px solid transparent',
                        cursor: 'pointer', transition: 'transform 0.15s', transform: form.color === c ? 'scale(1.15)' : 'scale(1)',
                      }}
                    />
                  ))}
                </div>
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-secondary" onClick={closeModal}>Cancel</button>
                <button type="submit" className="btn btn-primary">{editingCategory ? 'Update' : 'Create'}</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {toast && <div className={`toast toast-${toast.type}`}>{toast.message}</div>}
    </div>
  );
}
