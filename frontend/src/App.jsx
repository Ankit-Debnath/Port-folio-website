import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  LayoutDashboard, Menu, Moon, Sun, UserRound, X,
  GraduationCap, FolderKanban, MessageSquare, KeyRound, Sparkles
} from 'lucide-react'
import './App.css'

const API_BASE = (
  import.meta.env.VITE_API_BASE_URL ||
  import.meta.env.VITE_API_URL ||
  ''
).replace(/\/$/, '')
const API = !API_BASE
  ? '/api'
  : (API_BASE.endsWith('/api') ? API_BASE : `${API_BASE}/api`)
const BACKEND = API_BASE.endsWith('/api') ? API_BASE.slice(0, -4) : API_BASE

function mediaUrl(value) {
  if (!value) return ''
  if (/^https?:\/\//i.test(value)) return value
  return `${BACKEND}${value.startsWith('/') ? value : `/${value}`}`
}

async function getCsrfToken() {
  const response = await fetch(`${API}/csrf/`, {
    credentials: 'include',
  })
  if (!response.ok) {
    throw new Error('Unable to initialize CSRF protection. Please retry.')
  }
  const data = await response.json().catch(() => ({}))
  if (!data.csrfToken) {
    throw new Error('CSRF initialization failed: no token was returned.')
  }
  return data.csrfToken
}

async function api(path, options = {}) {
  const method = (options.method || 'GET').toUpperCase()
  const headers = {
    ...(options.headers || {}),
  }
  if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) {
    try {
      headers['X-CSRFToken'] = await getCsrfToken()
    } catch (error) {
      throw error
    }
  }
  const response = await fetch(`${API}${path}`, {
    ...options,
    credentials: 'include',
    headers,
  })
  if (!response.ok) throw new Error((await response.json().catch(() => ({}))).detail || 'Request failed')
  return response.status === 204 ? null : response.json()
}

function ThemeToggle({ theme, onToggle, compact = false }) {
  return (
    <button
      type="button"
      className={compact ? 'theme-toggle compact' : 'theme-toggle'}
      onClick={onToggle}
      aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}
      title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}
    >
      {theme === 'dark' ? <Sun size={17} /> : <Moon size={17} />}
    </button>
  )
}

function PublicPortfolio({ theme, onToggleTheme }) {
  const [data, setData] = useState({ profile: {}, projects: [], skills: [], education: [], experience: [], achievements: [] })
  const [menu, setMenu] = useState(false)
  const [contact, setContact] = useState({ name: '', email: '', subject: '', message: '' })
  const [sent, setSent] = useState('')

  useEffect(() => {
    Promise.all([
      api('/profile/'), api('/projects/'), api('/skills/'), api('/education/'),
      api('/experience/'), api('/achievements/'),
    ]).then(([profile, projects, skills, education, experience, achievements]) =>
      setData({ profile, projects, skills, education, experience, achievements })
    ).catch(() => {})
  }, [])

  const { profile } = data
  const skillCategories = data.skills.reduce((groups, skill) => {
    ;(groups[skill.category] ||= []).push(skill)
    return groups
  }, {})

  async function submitContact(event) {
    event.preventDefault()
    setSent('')
    try {
      await api('/contact/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(contact),
      })
      setSent('Message sent successfully.')
      setContact({ name: '', email: '', subject: '', message: '' })
    } catch (error) {
      setSent(error.message)
    }
  }

  const nav = ['About', 'Skills', 'Education', 'Projects', 'Experience', 'Contact']

  return (
    <div className="portfolio">
      <header className="topbar">
        <a className="brand" href="#home" aria-label="Go to home">
          <span className="brand-mark">A</span>
          <span>{profile.name || 'Ankit Debnath'}<small>Portfolio</small></span>
        </a>
        <button className="menu-button" onClick={() => setMenu(!menu)} aria-label="Toggle navigation">{menu ? <X size={22} /> : <Menu size={22} />}</button>
        <nav className={menu ? 'nav open' : 'nav'}>
          {nav.map(item => <a key={item} href={`#${item.toLowerCase()}`} onClick={() => setMenu(false)}>{item}</a>)}
          <ThemeToggle theme={theme} onToggle={onToggleTheme} compact />
          <a className="nav-admin" href="/admin">Admin</a>
        </nav>
      </header>

      <main>
        <section className="hero" id="home">
          <motion.div className="hero-copy" initial={{opacity:0,y:24}} animate={{opacity:1,y:0}} transition={{duration:.55,ease:'easeOut'}}>
            <p className="eyebrow">HELLO, I'M</p>
            <h1>{profile.name || 'Ankit Debnath'}<span>.</span></h1>
            <h2>{profile.title || 'AI & Machine Learning Engineer'}</h2>
            <p className="intro">{profile.bio || 'Computer Science Engineering student specializing in Artificial Intelligence and Machine Learning.'}</p>
            <div className="hero-actions">
              {profile.resume ? <a className="button primary" href={mediaUrl(profile.resume)} target="_blank">Download Resume</a> : null}
              <a className="button secondary" href="#projects">View My Work</a>
            </div>
            <div className="socials">
              {profile.github_url && <a href={profile.github_url} target="_blank" rel="noreferrer">GitHub ↗</a>}
              {profile.linkedin_url && <a href={profile.linkedin_url} target="_blank" rel="noreferrer">LinkedIn ↗</a>}
            </div>
          </motion.div>
          <motion.div className="hero-visual" initial={{opacity:0,scale:.96}} animate={{opacity:1,scale:1}} transition={{duration:.65,delay:.12,ease:'easeOut'}}>
            <div className="portrait">
              {profile.profile_image ? <img src={mediaUrl(profile.profile_image)} alt={profile.name} /> :
                <div className="avatar"><span>A</span><small>AD</small></div>}
            </div>
            <div className="orbit orbit-one"></div>
            <div className="orbit orbit-two"></div>
          </motion.div>
        </section>

        <section className="section" id="about">
          <div className="section-heading"><p>01</p><h2>About Me</h2></div>
          <div className="about-grid">
            <p>{profile.bio || 'I build practical, human-focused technology using artificial intelligence and modern web development.'}</p>
            <div className="facts">
              <div><strong>AI / ML</strong><span>Specialization</span></div>
              <div><strong>Full-Stack</strong><span>Development</span></div>
              <div><strong>Research</strong><span>Driven</span></div>
            </div>
          </div>
        </section>

        {data.skills.length > 0 && <section className="section" id="skills">
          <div className="section-heading"><p>02</p><h2>Technical Skills</h2></div>
          <div className="skills-grid">
            {Object.entries(skillCategories).map(([category, skills]) =>
              <article className="skill-card" key={category}>
                <h3>{category}</h3>
                {skills.map(skill => <div className="skill-row" key={skill.id}><span>{skill.name}</span>{skill.proficiency && <small>{skill.proficiency}</small>}</div>)}
              </article>)}
          </div>
        </section>}

        {data.education.length > 0 && <section className="section" id="education">
          <div className="section-heading"><p>03</p><h2>Education</h2></div>
          <div className="timeline">
            {data.education.map(item => <article className="timeline-item" key={item.id}>
              <div className="timeline-year">{item.start_year} — {item.end_year}</div>
              <div><h3>{item.degree}</h3><h4>{item.institution}</h4>{item.specialization && <p>{item.specialization}</p>}<p>{item.description}</p></div>
            </article>)}
          </div>
        </section>}

        {data.projects.length > 0 && <section className="section" id="projects">
          <div className="section-heading"><p>04</p><h2>Featured Projects</h2></div>
          <div className="project-grid">
            {data.projects.map(project => <article className="project-card" key={project.id}>
              <div className="project-image">{project.image ? <img src={project.image} alt="" /> : <div className="project-placeholder">{project.title.charAt(0)}</div>}</div>
              <div className="project-body">
                {project.category && <span className="tag">{project.category}</span>}
                <h3>{project.title}</h3>
                <p>{project.description}</p>
                <div className="tech">{(project.technologies || []).map(tech => <span key={tech}>{tech}</span>)}</div>
                <div className="project-links">
                  {project.github_url && <a href={project.github_url} target="_blank" rel="noreferrer">GitHub ↗</a>}
                  {project.live_url && <a href={project.live_url} target="_blank" rel="noreferrer">Live Demo ↗</a>}
                </div>
              </div>
            </article>)}
          </div>
        </section>}

        {data.experience.length > 0 && <section className="section" id="experience">
          <div className="section-heading"><p>05</p><h2>Experience</h2></div>
          <div className="cards">
            {data.experience.map(item => <article className="info-card" key={item.id}>
              <span className="date">{item.start_date} — {item.is_current ? 'Present' : item.end_date}</span><h3>{item.position}</h3><h4>{item.organization}</h4><p>{item.description}</p>
            </article>)}
          </div>
          {data.achievements.length > 0 && <div className="achievements">
            <h3>Achievements & Certifications</h3>
            {data.achievements.map(item => <div className="achievement" key={item.id}><div className="achievement-icon">✓</div><div><strong>{item.title}</strong><span>{item.organization}</span></div>{item.certificate_url && <a href={item.certificate_url} target="_blank">View ↗</a>}</div>)}
          </div>}
        </section>}

        <section className="section contact" id="contact">
          <div className="section-heading"><p>06</p><h2>Get In Touch</h2></div>
          <div className="contact-grid">
            <div><h3>Have a project in mind?</h3><p>I'm always open to discussing new opportunities, collaborations, or interesting ideas.</p>
              {profile.email && <a className="email" href={`mailto:${profile.email}`}>{profile.email}</a>}
            </div>
            <form onSubmit={submitContact}>
              <div className="form-row"><input required placeholder="Your name" value={contact.name} onChange={e => setContact({...contact, name: e.target.value})} /><input required type="email" placeholder="Email address" value={contact.email} onChange={e => setContact({...contact, email: e.target.value})} /></div>
              <input required placeholder="Subject" value={contact.subject} onChange={e => setContact({...contact, subject: e.target.value})} />
              <textarea required minLength="10" placeholder="Tell me about your project..." value={contact.message} onChange={e => setContact({...contact, message: e.target.value})} />
              <button className="button primary" type="submit">Send Message</button>{sent && <p className="form-status">{sent}</p>}
            </form>
          </div>
        </section>
      </main>
      <footer><span>© {new Date().getFullYear()} {profile.name || 'Ankit Debnath'}</span><a href="#home">Back to top ↑</a></footer>
    </div>
  )
}

function AdminDashboard({ theme, onToggleTheme }) {
  const [user, setUser] = useState(null)
  const [login, setLogin] = useState({ username: '', password: '' })
  const [error, setError] = useState('')
  const [section, setSection] = useState('overview')
  const [stats, setStats] = useState({})
  const [projects, setProjects] = useState([])
  const [skills, setSkills] = useState([])
  const [education, setEducation] = useState([])
  const [messages, setMessages] = useState([])
  const [selectedMessage, setSelectedMessage] = useState(null)
  const [profile, setProfile] = useState({})
  const [projectForm, setProjectForm] = useState({ title: '', description: '', technologies: '', category: '', github_url: '', live_url: '', is_featured: false, is_published: true })
  const [editingProjectId, setEditingProjectId] = useState(null)
  const [skillForm, setSkillForm] = useState({ name: '', category: '', proficiency: '', display_order: 0 })
  const [editingSkillId, setEditingSkillId] = useState(null)
  const [educationForm, setEducationForm] = useState({ institution: '', degree: '', specialization: '', start_year: '', end_year: '', description: '' })
  const [editingEducationId, setEditingEducationId] = useState(null)
  const [profileImage, setProfileImage] = useState(null)
  const [profileImagePreview, setProfileImagePreview] = useState('')
  const [passwordForm, setPasswordForm] = useState({ current_password: '', new_password: '', confirm_password: '' })
  const [passwordStatus, setPasswordStatus] = useState('')

  useEffect(() => {
    api('/auth/me/').then(setUser).catch(() => setUser(null))
  }, [])

  useEffect(() => {
    if (!user) return
    Promise.all([api('/admin/dashboard/'), api('/admin/projects/'), api('/admin/skills/'), api('/admin/education/'), api('/admin/messages/'), api('/admin/profile/')])
      .then(([nextStats, nextProjects, nextSkills, nextEducation, nextMessages, nextProfile]) => {
        setStats(nextStats); setProjects(nextProjects); setSkills(nextSkills); setEducation(nextEducation); setMessages(nextMessages); setProfile(nextProfile); setProfileImagePreview(mediaUrl(nextProfile.profile_image))
      }).catch(setError)
  }, [user])

  async function signIn(event) {
    event.preventDefault(); setError('')
    try { setUser(await api('/auth/login/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(login) })) }
    catch (error) { setError(error.message) }
  }

  async function logout() {
    await api('/auth/logout/', { method: 'POST' }); setUser(null)
  }

  async function createProject(event) {
    event.preventDefault()
    try {
      const payload = { ...projectForm, technologies: projectForm.technologies.split(',').map(v => v.trim()).filter(Boolean) }
      if (editingProjectId) {
        const updated = await api(`/admin/projects/${editingProjectId}/`, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
        setProjects(projects.map(project => project.id === editingProjectId ? updated : project))
      } else {
        const created = await api('/admin/projects/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
        setProjects([created, ...projects])
      }
      setProjectForm({ title: '', description: '', technologies: '', category: '', github_url: '', live_url: '', is_featured: false, is_published: true })
      setEditingProjectId(null)
    } catch (error) { setError(error.message) }
  }

  function editProject(project) {
    setEditingProjectId(project.id)
    setProjectForm({
      title: project.title || '',
      description: project.description || '',
      technologies: (project.technologies || []).join(', '),
      category: project.category || '',
      github_url: project.github_url || '',
      live_url: project.live_url || '',
      is_featured: Boolean(project.is_featured),
      is_published: Boolean(project.is_published),
    })
  }

  async function removeProject(id) {
    if (!window.confirm('Delete this project? This action cannot be undone.')) return
    await api(`/admin/projects/${id}/`, { method: 'DELETE' })
    setProjects(projects.filter(project => project.id !== id))
  }

  async function togglePublish(project) {
    const updated = await api(`/admin/projects/${project.id}/`, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ is_published: !project.is_published }) })
    setProjects(projects.map(item => item.id === project.id ? updated : item))
  }

  async function createSkill(event) {
    event.preventDefault()
    setError('')
    try {
      const payload = { ...skillForm, display_order: Number(skillForm.display_order) || 0 }
      if (editingSkillId) {
        const updated = await api(`/admin/skills/${editingSkillId}/`, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
        setSkills(skills.map(skill => skill.id === editingSkillId ? updated : skill).sort((a, b) => a.display_order - b.display_order))
      } else {
        const created = await api('/admin/skills/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
        setSkills([...skills, created].sort((a, b) => a.display_order - b.display_order))
        setStats({ ...stats, skills: (stats.skills || 0) + 1 })
      }
      setSkillForm({ name: '', category: '', proficiency: '', display_order: 0 })
      setEditingSkillId(null)
    } catch (error) {
      setError(error.message)
    }
  }

  function editSkill(skill) {
    setEditingSkillId(skill.id)
    setSkillForm({
      name: skill.name || '',
      category: skill.category || '',
      proficiency: skill.proficiency || '',
      display_order: skill.display_order || 0,
    })
  }

  async function saveEducation(event) {
    event.preventDefault()
    setError('')
    const payload = {
      ...educationForm,
      start_year: Number(educationForm.start_year),
      end_year: Number(educationForm.end_year),
    }
    try {
      if (editingEducationId) {
        const updated = await api(`/admin/education/${editingEducationId}/`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        })
        setEducation(education.map(item => item.id === editingEducationId ? updated : item))
      } else {
        const created = await api('/admin/education/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        })
        setEducation([...education, created])
        setStats({ ...stats, education: (stats.education || 0) + 1 })
      }
      setEducationForm({ institution: '', degree: '', specialization: '', start_year: '', end_year: '', description: '' })
      setEditingEducationId(null)
    } catch (error) {
      setError(error.message)
    }
  }

  function editEducation(item) {
    setEditingEducationId(item.id)
    setEducationForm({
      institution: item.institution || '',
      degree: item.degree || '',
      specialization: item.specialization || '',
      start_year: item.start_year || '',
      end_year: item.end_year || '',
      description: item.description || '',
    })
  }

  async function removeEducation(id) {
    if (!window.confirm('Delete this education entry? This action cannot be undone.')) return
    setError('')
    try {
      await api(`/admin/education/${id}/`, { method: 'DELETE' })
      setEducation(education.filter(item => item.id !== id))
      setStats({ ...stats, education: Math.max((stats.education || 0) - 1, 0) })
      if (editingEducationId === id) {
        setEditingEducationId(null)
        setEducationForm({ institution: '', degree: '', specialization: '', start_year: '', end_year: '', description: '' })
      }
    } catch (error) {
      setError(error.message)
    }
  }

  async function saveProfile(event) {
    event.preventDefault()
    setError('')
    try {
      const formData = new FormData()
      ;['name', 'title', 'bio', 'email', 'github_url', 'linkedin_url'].forEach(field => {
        formData.append(field, profile[field] || '')
      })
      if (profileImage) formData.append('profile_image', profileImage)
      const updated = await api('/admin/profile/', { method: 'PATCH', body: formData })
      setProfile(updated)
      setProfileImage(null)
      setProfileImagePreview(mediaUrl(updated.profile_image))
    } catch (error) {
      setError(error.message)
    }
  }

  function selectProfileImage(event) {
    const file = event.target.files?.[0]
    if (!file) return
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
      setError('Profile picture must be a JPG, PNG, or WebP image.')
      event.target.value = ''
      return
    }
    if (file.size > 5 * 1024 * 1024) {
      setError('Profile picture must be smaller than 5 MB.')
      event.target.value = ''
      return
    }
    setError('')
    setProfileImage(file)
    setProfileImagePreview(URL.createObjectURL(file))
  }

  async function openMessage(message) {
    setSelectedMessage(message)
    if (!message.is_read) {
      try {
        const updated = await api(`/admin/messages/${message.id}/`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ is_read: true }),
        })
        setMessages(messages.map(item => item.id === message.id ? updated : item))
        setSelectedMessage(updated)
        setStats({ ...stats, unread_messages: Math.max((stats.unread_messages || 0) - 1, 0) })
      } catch (error) {
        setError(error.message)
      }
    }
  }

  async function deleteMessage(id) {
    if (!window.confirm('Delete this message? This action cannot be undone.')) return
    try {
      const target = messages.find(item => item.id === id)
      await api(`/admin/messages/${id}/`, { method: 'DELETE' })
      setMessages(messages.filter(item => item.id !== id))
      setSelectedMessage(null)
      setStats({
        ...stats,
        messages: Math.max((stats.messages || 0) - 1, 0),
        unread_messages: target && !target.is_read ? Math.max((stats.unread_messages || 0) - 1, 0) : stats.unread_messages,
      })
    } catch (error) {
      setError(error.message)
    }
  }

  async function changePassword(event) {
    event.preventDefault()
    setError('')
    setPasswordStatus('')
    if (passwordForm.new_password !== passwordForm.confirm_password) {
      setPasswordStatus('New password and confirmation do not match.')
      return
    }
    try {
      const result = await api('/auth/change-password/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(passwordForm),
      })
      setPasswordStatus(result.detail)
      setPasswordForm({ current_password: '', new_password: '', confirm_password: '' })
    } catch (error) {
      setPasswordStatus(error.message)
    }
  }

  if (!user) return (
    <div className="login-page">
      <form className="login-card" onSubmit={signIn}>
        <a className="brand" href="/"><span className="brand-mark">A</span><span>Portfolio<small>Admin</small></span></a>
        <h1>Welcome back</h1><p>Sign in to manage your portfolio.</p>
        <label>Username<input required value={login.username} onChange={e => setLogin({...login, username: e.target.value})} /></label>
        <label>Password<input required type="password" value={login.password} onChange={e => setLogin({...login, password: e.target.value})} /></label>
        {error && <div className="error">{error}</div>}
        <button className="button primary" type="submit">Sign In</button>
      </form>
    </div>
  )

  return (
    <div className="admin-shell">
      <aside className="sidebar">
        <a className="brand" href="/"><span className="brand-mark">A</span><span>Portfolio<small>Admin</small></span></a>
        <nav>
          {[
            ['overview','Dashboard', LayoutDashboard], ['projects','Projects', FolderKanban],
            ['skills','Skills', Sparkles], ['education','Education', GraduationCap],
            ['messages','Messages', MessageSquare], ['profile','Profile', UserRound],
            ['password','Password', KeyRound],
          ].map(([key, label, Icon]) =>
            <button className={section === key ? 'active' : ''} key={key} onClick={() => setSection(key)}>
              <Icon size={18} /><span>{label}</span>
            </button>)}
        </nav>
        <button className="logout" onClick={logout}>Log out</button>
      </aside>
      <main className="admin-main">
        <header>
          <div><p>ADMIN DASHBOARD</p><h1>{section === 'overview' ? 'Overview' : section[0].toUpperCase() + section.slice(1)}</h1></div>
          <div className="admin-header-actions">
            <ThemeToggle theme={theme} onToggle={onToggleTheme} compact />
            <span className="user-chip">{user.username}</span>
          </div>
        </header>
        {error && <div className="error">{error}</div>}
        {section === 'overview' && <div className="stat-grid">
          {[['Total Projects', stats.total], ['Published', stats.published], ['Drafts', stats.drafts], ['Skills', stats.skills], ['Messages', stats.messages], ['Unread', stats.unread_messages]].map(([label, value]) => <article key={label}><span>{label}</span><strong>{value || 0}</strong></article>)}
        </div>}
        {section === 'projects' && <div>
          <form className="admin-form" onSubmit={createProject}>
            <h2>{editingProjectId ? 'Edit Project' : 'Add Project'}</h2>
            <div className="form-row"><input required placeholder="Project title" value={projectForm.title} onChange={e => setProjectForm({...projectForm, title: e.target.value})} /><input placeholder="Category" value={projectForm.category} onChange={e => setProjectForm({...projectForm, category: e.target.value})} /></div>
            <textarea required placeholder="Description" value={projectForm.description} onChange={e => setProjectForm({...projectForm, description: e.target.value})} />
            <input placeholder="Technologies (comma separated)" value={projectForm.technologies} onChange={e => setProjectForm({...projectForm, technologies: e.target.value})} />
            <div className="form-row"><input placeholder="GitHub URL" value={projectForm.github_url} onChange={e => setProjectForm({...projectForm, github_url: e.target.value})} /><input placeholder="Live URL" value={projectForm.live_url} onChange={e => setProjectForm({...projectForm, live_url: e.target.value})} /></div>
            <label className="check"><input type="checkbox" checked={projectForm.is_featured} onChange={e => setProjectForm({...projectForm, is_featured: e.target.checked})} /> Featured</label>
            <div style={{display:'flex',gap:'8px'}}>
              <button className="button primary" type="submit">{editingProjectId ? 'Save Changes' : 'Add Project'}</button>
              {editingProjectId && <button className="button secondary" type="button" onClick={() => { setEditingProjectId(null); setProjectForm({ title: '', description: '', technologies: '', category: '', github_url: '', live_url: '', is_featured: false, is_published: true }) }}>Cancel</button>}
            </div>
          </form>
          <div className="table"><div className="table-head"><span>Project</span><span>Category</span><span>Status</span><span>Actions</span></div>
            {projects.map(project => <div className="table-row" key={project.id}>
              <strong>{project.title}</strong>
              <span>{project.category || '—'}</span>
              <span className={project.is_published ? 'status published' : 'status draft'}>{project.is_published ? 'Published' : 'Draft'}</span>
              <div>
                <button onClick={() => editProject(project)}>Edit</button>
                <button onClick={() => togglePublish(project)}>{project.is_published ? 'Unpublish' : 'Publish'}</button>
                <button className="danger" onClick={() => removeProject(project.id)}>Delete</button>
              </div>
            </div>)}
          </div>
        </div>}
        {section === 'skills' && <div>
          <form className="admin-form" onSubmit={createSkill}>
            <h2>{editingSkillId ? 'Edit Skill' : 'Add Skill'}</h2>
            <div className="form-row">
              <input required placeholder="Skill name" value={skillForm.name} onChange={e => setSkillForm({...skillForm, name: e.target.value})} />
              <input required placeholder="Category" value={skillForm.category} onChange={e => setSkillForm({...skillForm, category: e.target.value})} />
            </div>
            <div className="form-row">
              <input placeholder="Proficiency (optional)" value={skillForm.proficiency} onChange={e => setSkillForm({...skillForm, proficiency: e.target.value})} />
              <input type="number" min="0" placeholder="Display order" value={skillForm.display_order} onChange={e => setSkillForm({...skillForm, display_order: e.target.value})} />
            </div>
            <div style={{display:'flex',gap:'8px'}}>
              <button className="button primary" type="submit">{editingSkillId ? 'Save Changes' : 'Add Skill'}</button>
              {editingSkillId && <button className="button secondary" type="button" onClick={() => { setEditingSkillId(null); setSkillForm({ name: '', category: '', proficiency: '', display_order: 0 }) }}>Cancel</button>}
            </div>
          </form>
          <div className="table">
            <div className="table-head"><span>Skill</span><span>Category</span><span>Proficiency</span><span>Actions</span></div>
            {skills.map(skill => <div className="table-row" key={skill.id}>
              <strong>{skill.name}</strong><span>{skill.category}</span><span>{skill.proficiency || '—'}</span>
              <div>
                <button onClick={() => editSkill(skill)}>Edit</button>
                <button className="danger" onClick={async () => { if (!window.confirm('Delete this skill?')) return; await api(`/admin/skills/${skill.id}/`, { method: 'DELETE' }); setSkills(skills.filter(item => item.id !== skill.id)); setStats({ ...stats, skills: Math.max((stats.skills || 0) - 1, 0) }) }}>Delete</button>
              </div>
            </div>)}
          </div>
        </div>}
        {section === 'education' && <div>
          <form className="admin-form" onSubmit={saveEducation}>
            <h2>{editingEducationId ? 'Edit Education' : 'Add Education'}</h2>
            <div className="form-row">
              <input required placeholder="Institution" value={educationForm.institution} onChange={e => setEducationForm({...educationForm, institution: e.target.value})} />
              <input required placeholder="Degree" value={educationForm.degree} onChange={e => setEducationForm({...educationForm, degree: e.target.value})} />
            </div>
            <input placeholder="Specialization" value={educationForm.specialization} onChange={e => setEducationForm({...educationForm, specialization: e.target.value})} />
            <div className="form-row">
              <input required type="number" min="1900" max="2100" placeholder="Start year" value={educationForm.start_year} onChange={e => setEducationForm({...educationForm, start_year: e.target.value})} />
              <input required type="number" min="1900" max="2100" placeholder="End year" value={educationForm.end_year} onChange={e => setEducationForm({...educationForm, end_year: e.target.value})} />
            </div>
            <textarea placeholder="Description" value={educationForm.description} onChange={e => setEducationForm({...educationForm, description: e.target.value})} />
            <div style={{display:'flex', gap:'8px'}}>
              <button className="button primary" type="submit">{editingEducationId ? 'Save Changes' : 'Add Education'}</button>
              {editingEducationId && <button className="button secondary" type="button" onClick={() => { setEditingEducationId(null); setEducationForm({ institution: '', degree: '', specialization: '', start_year: '', end_year: '', description: '' }) }}>Cancel</button>}
            </div>
          </form>
          <div className="education-list">
            {education.map(item => <article className="education-row" key={item.id}>
              <div className="education-main">
                <strong>{item.degree}</strong>
                <span>{item.institution}</span>
                {item.specialization && <small>{item.specialization}</small>}
              </div>
              <span className="education-years">{item.start_year} — {item.end_year}</span>
              <div className="education-actions">
                <button onClick={() => editEducation(item)}>Edit</button>
                <button className="danger" onClick={() => removeEducation(item.id)}>Delete</button>
              </div>
            </article>)}
          </div>
        </div>}
        {section === 'messages' && <div className="messages-layout">
          <div className="message-list">
            {messages.length === 0 ? <div className="empty-state">No contact messages yet.</div> :
              messages.map(message => <button className={`message-row ${message.is_read ? '' : 'unread'} ${selectedMessage?.id === message.id ? 'selected' : ''}`} key={message.id} onClick={() => openMessage(message)}>
                <span className="message-avatar">{message.name.charAt(0).toUpperCase()}</span>
                <span className="message-summary"><strong>{message.name}</strong><small>{message.subject}</small></span>
                <span className="message-date">{new Date(message.created_at).toLocaleDateString()}</span>
              </button>)}
          </div>
          <div className="message-detail">
            {selectedMessage ? <>
              <div className="message-detail-header">
                <div><span>MESSAGE</span><h2>{selectedMessage.subject}</h2></div>
                <button className="danger" onClick={() => deleteMessage(selectedMessage.id)}>Delete</button>
              </div>
              <div className="message-sender"><strong>{selectedMessage.name}</strong><a href={`mailto:${selectedMessage.email}`}>{selectedMessage.email}</a><small>{new Date(selectedMessage.created_at).toLocaleString()}</small></div>
              <p className="message-body">{selectedMessage.message}</p>
              <a
                className="button primary"
                href={`https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(selectedMessage.email)}&su=${encodeURIComponent(`Re: ${selectedMessage.subject}`)}&body=${encodeURIComponent(`\n\n---\nFrom: ${selectedMessage.name} <${selectedMessage.email}>\n\n${selectedMessage.message}`)}`}
                target="_blank"
                rel="noopener noreferrer"
              >Reply by Gmail</a>
            </> : <div className="empty-state">Select a message to view it.</div>}
          </div>
        </div>}
        {section === 'profile' && <form className="admin-form" onSubmit={saveProfile}>
          <h2>Personal Information</h2>
          <div className="profile-image-admin">
            <div className="profile-image-preview">
              {profileImagePreview ? <img src={profileImagePreview} alt="Profile preview" /> : <span>{(profile.name || 'A').charAt(0).toUpperCase()}</span>}
            </div>
            <label>Profile picture<input type="file" accept="image/jpeg,image/png,image/webp" onChange={selectProfileImage} /></label>
          </div>
          <div className="form-row"><label>Name<input value={profile.name || ''} onChange={e => setProfile({...profile, name: e.target.value})} /></label><label>Professional title<input value={profile.title || ''} onChange={e => setProfile({...profile, title: e.target.value})} /></label></div>
          <label>Email<input type="email" value={profile.email || ''} onChange={e => setProfile({...profile, email: e.target.value})} /></label>
          <label>Bio<textarea value={profile.bio || ''} onChange={e => setProfile({...profile, bio: e.target.value})} /></label>
          <div className="form-row"><label>GitHub URL<input value={profile.github_url || ''} onChange={e => setProfile({...profile, github_url: e.target.value})} /></label><label>LinkedIn URL<input value={profile.linkedin_url || ''} onChange={e => setProfile({...profile, linkedin_url: e.target.value})} /></label></div>
          <button className="button primary" type="submit">Save Changes</button>
        </form>}
        {section === 'password' && <form className="admin-form password-form" onSubmit={changePassword}>
          <h2>Change Password</h2>
          <p>Use at least 8 characters. The new password will replace the current administrator password.</p>
          <label>Current password<input required type="password" autoComplete="current-password" value={passwordForm.current_password} onChange={e => setPasswordForm({...passwordForm, current_password: e.target.value})} /></label>
          <label>New password<input required type="password" autoComplete="new-password" minLength="8" value={passwordForm.new_password} onChange={e => setPasswordForm({...passwordForm, new_password: e.target.value})} /></label>
          <label>Confirm new password<input required type="password" autoComplete="new-password" minLength="8" value={passwordForm.confirm_password} onChange={e => setPasswordForm({...passwordForm, confirm_password: e.target.value})} /></label>
          {passwordStatus && <div className={passwordStatus.includes('successfully') ? 'password-success' : 'error'}>{passwordStatus}</div>}
          <button className="button primary" type="submit">Change Password</button>
        </form>}
      </main>
    </div>
  )
}

export default function App() {
  const [theme, setTheme] = useState(() => localStorage.getItem('portfolio-theme') || 'light')

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    localStorage.setItem('portfolio-theme', theme)
  }, [theme])

  const toggleTheme = () => setTheme(current => current === 'dark' ? 'light' : 'dark')

  return window.location.pathname.startsWith('/admin')
    ? <AdminDashboard theme={theme} onToggleTheme={toggleTheme} />
    : <PublicPortfolio theme={theme} onToggleTheme={toggleTheme} />
}
