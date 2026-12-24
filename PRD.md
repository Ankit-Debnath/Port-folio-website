# PROJECT REQUIREMENTS DOCUMENT (PRD)

## Personal Portfolio Website

**Project Type:** Full-Stack Web Application  
**Frontend:** React.js  
**Backend:** Django + Django REST Framework  
**Database:** PostgreSQL / SQLite (development)  
**Authentication:** Django Session Authentication  
**Deployment Target:** Free-tier hosting platforms  
**Document Version:** 1.0

---

# 1. Project Overview

## 1.1 Project Description

The Personal Portfolio Website is a full-stack web application designed to showcase professional information, technical skills, academic background, projects, achievements, and contact information.

The website will provide a clean, modern, minimal, and responsive interface for visitors while offering a secure administrative dashboard through which the portfolio owner can manage website content without modifying source code.

The application will have two primary interfaces:

- **Public Portfolio:** A professional website accessible to everyone.
- **Admin Dashboard:** A private management interface accessible only to the portfolio owner.

## 1.2 Project Objectives

1. Build a professional online presence.
2. Showcase technical skills and software development projects.
3. Display academic qualifications and professional achievements.
4. Provide visitors with access to GitHub repositories and deployed projects.
5. Allow the portfolio owner to manage content dynamically.
6. Implement secure authentication and authorization.
7. Deploy the application using free or low-cost hosting services.

---

# 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Build Tool | Vite |
| Styling | CSS / Tailwind CSS |
| Backend | Python Django |
| API | Django REST Framework |
| Authentication | Django Session Authentication |
| Database | SQLite / PostgreSQL |
| API Communication | Axios or Fetch API |
| Version Control | Git and GitHub |
| Frontend Deployment | Vercel / Netlify |
| Backend Deployment | Render |
| Image Storage | Local media / external image hosting |

### Architecture

The application will follow a decoupled frontend-backend architecture.

```text
              USER
                |
                v
        REACT FRONTEND
                |
          REST API (HTTPS)
                |
                v
         DJANGO BACKEND
                |
        -----------------
        |               |
        v               v
     DATABASE       MEDIA FILES
        |
        v
   PORTFOLIO DATA
```

The React frontend will communicate with Django through REST API endpoints.

Django will handle authentication, authorization, business logic, data validation, and database operations.

---

# 3. User Roles

The application will support two types of users.

## 3.1 Public Visitor

A public visitor can:

- View the homepage.
- Explore the About section.
- View technical skills.
- Browse academic information.
- Explore projects.
- Open GitHub repositories.
- Visit deployed project links.
- Download the resume.
- Contact the portfolio owner.

Public visitors will not have permission to modify any website content.

## 3.2 Administrator (Portfolio Owner)

The administrator will have complete control over portfolio content.

The administrator can:

- Log in securely.
- Access the admin dashboard.
- Update personal information.
- Add, edit, and delete projects.
- Manage technical skills.
- Update education information.
- Manage achievements and certifications.
- Update resume information.
- Manage contact information.
- Publish or unpublish projects.
- Log out securely.

**Important:** There will be only one authorized portfolio administrator. Public registration will not be available.

---

# 4. Functional Requirements

## 4.1 Public Portfolio Website

### FR-01: Homepage

The homepage should contain:

- Personal name.
- Professional designation.
- Short professional introduction.
- Profile image or avatar.
- Primary call-to-action buttons.
- GitHub and LinkedIn links.
- Navigation menu.

Example introduction:

"Computer Science Engineering student specializing in Artificial Intelligence and Machine Learning, passionate about building intelligent applications and solving real-world problems."

### FR-02: About Section

Display:

- Personal introduction.
- Academic background.
- Areas of interest.
- Career objectives.
- Professional summary.

### FR-03: Skills Section

Display technical skills grouped into categories.

Suggested categories:

- Programming Languages
- Web Development
- Machine Learning
- Deep Learning
- Generative AI
- Databases
- Developer Tools

The administrator should be able to add, edit, and remove skills.

### FR-04: Education Section

Display academic information, including:

- Institution name.
- Degree.
- Department or specialization.
- Academic duration.
- Academic performance.
- Relevant academic achievements.

### FR-05: Projects Section

This is one of the most important sections.

Each project should display:

- Project title.
- Project description.
- Project thumbnail.
- Technologies used.
- GitHub repository URL.
- Live deployment URL (if available).
- Project category.
- Featured status.

Visitors should be able to click on a project to view more information.

Projects should be displayed using clean, consistent project cards.

### FR-06: Experience and Achievements

Display relevant information such as:

- Internships.
- Research experience.
- Certifications.
- Academic achievements.
- Workshops and technical events.

This section should support optional entries so that empty sections do not appear on the public website.

### FR-07: Resume

Provide a Download Resume button.

The administrator should be able to upload or replace the resume through the dashboard.

### FR-08: Contact Section

Display:

- Professional email address.
- LinkedIn profile.
- GitHub profile.
- Other relevant social links.

An optional contact form can allow visitors to submit messages.

The contact form should include:

- Name.
- Email.
- Subject.
- Message.

Implement server-side validation and basic spam protection.

---

# 5. Admin Dashboard Requirements

## 5.1 Authentication

### FR-09: Administrator Login

The administrator should log in using:

- Email or username.
- Password.

Requirements:

- Django authentication system.
- Secure password hashing.
- CSRF protection.
- Session-based authentication.
- Secure session cookies in production.
- Login and logout functionality.
- No public signup or registration.

### FR-10: Dashboard Overview

After successful login, the administrator should see a dashboard containing:

- Total projects.
- Published projects.
- Draft projects.
- Total skills.
- Quick content management links.

The dashboard should have a sidebar or navigation menu.

## 5.2 Content Management

### FR-11: Project Management

The administrator should be able to:

| Operation | Description |
|---|---|
| Create | Add a new project |
| Read | View existing projects |
| Update | Edit project information |
| Delete | Remove a project |
| Publish | Make a project publicly visible |
| Unpublish | Hide a project from visitors |

### FR-12: Skills Management

Allow the administrator to:

- Add new skills.
- Edit skill names.
- Assign categories.
- Change proficiency labels if needed.
- Delete skills.

### FR-13: Education Management

Allow the administrator to manage academic information dynamically.

### FR-14: Experience Management

Allow the administrator to add, update, and remove internships, work experience, and research experience.

### FR-15: Achievement Management

Allow the administrator to manage certifications and achievements.

### FR-16: Profile Management

Allow the administrator to update:

- Name.
- Professional title.
- Profile description.
- Profile image.
- Email.
- Social media links.
- Resume.

---

# 6. UI/UX Requirements

## 6.1 Design Philosophy

The website should follow a:

- Minimalist design.
- Professional appearance.
- Light color scheme.
- Clean typography.
- Consistent spacing.
- Subtle animations.
- Modern card-based layout.

Avoid unnecessary visual effects, excessive gradients, and clutter.

## 6.2 Suggested Color Palette

| Element | Suggested Color |
|---|---|
| Main Background | #FFFFFF |
| Secondary Background | #F8FAFC |
| Primary Text | #0F172A |
| Secondary Text | #64748B |
| Accent | #2563EB |
| Borders | #E2E8F0 |

## 6.3 Responsive Design

The website must support:

- Desktop computers.
- Laptops.
- Tablets.
- Mobile phones.

The admin dashboard should also be responsive.

## 6.4 Navigation

Suggested navigation:

Home | About | Skills | Education | Projects | Experience | Contact

The administrator should have a separate dashboard navigation.

---

# 7. Database Requirements

The database should be designed to support dynamic portfolio management.

## 7.1 Proposed Database Models

### 1. Profile

| Field | Type |
|---|---|
| id | Primary Key |
| name | CharField |
| title | CharField |
| bio | TextField |
| email | EmailField |
| profile_image | ImageField |
| github_url | URLField |
| linkedin_url | URLField |
| resume | FileField |

### 2. Project

| Field | Type |
|---|---|
| id | Primary Key |
| title | CharField |
| slug | SlugField |
| description | TextField |
| technologies | JSONField / related model |
| image | ImageField |
| github_url | URLField |
| live_url | URLField |
| category | CharField |
| is_featured | BooleanField |
| is_published | BooleanField |
| created_at | DateTimeField |
| updated_at | DateTimeField |

### 3. Skill

| Field | Type |
|---|---|
| id | Primary Key |
| name | CharField |
| category | CharField |
| display_order | IntegerField |

### 4. Education

| Field | Type |
|---|---|
| id | Primary Key |
| institution | CharField |
| degree | CharField |
| specialization | CharField |
| start_year | IntegerField |
| end_year | IntegerField |
| description | TextField |

### 5. Experience

| Field | Type |
|---|---|
| id | Primary Key |
| organization | CharField |
| position | CharField |
| description | TextField |
| start_date | DateField |
| end_date | DateField |
| is_current | BooleanField |

### 6. Achievement

| Field | Type |
|---|---|
| id | Primary Key |
| title | CharField |
| organization | CharField |
| description | TextField |
| certificate_url | URLField |
| date | DateField |

### 7. ContactMessage (Optional)

| Field | Type |
|---|---|
| id | Primary Key |
| name | CharField |
| email | EmailField |
| subject | CharField |
| message | TextField |
| created_at | DateTimeField |
| is_read | BooleanField |

---

# 8. API Requirements

Django REST Framework will provide the APIs required by React.

## 8.1 Public API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/profile/ | Retrieve profile |
| GET | /api/projects/ | Retrieve published projects |
| GET | /api/projects/{slug}/ | Retrieve project details |
| GET | /api/skills/ | Retrieve skills |
| GET | /api/education/ | Retrieve education |
| GET | /api/experience/ | Retrieve experience |
| GET | /api/achievements/ | Retrieve achievements |
| POST | /api/contact/ | Submit contact message |

## 8.2 Admin API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/auth/login/ | Administrator login |
| POST | /api/auth/logout/ | Administrator logout |
| GET | /api/auth/me/ | Check authentication |
| GET/POST | /api/admin/projects/ | List/create projects |
| GET/PUT/PATCH/DELETE | /api/admin/projects/{id}/ | Manage individual project |
| GET/POST | /api/admin/skills/ | Manage skills |
| GET/POST | /api/admin/education/ | Manage education |
| GET/POST | /api/admin/experience/ | Manage experience |
| GET/POST | /api/admin/achievements/ | Manage achievements |
| GET/PATCH | /api/admin/profile/ | Manage profile |

All administrative endpoints must require authentication and appropriate permissions.

---

# 9. Security Requirements

1. Use Django's built-in authentication system.
2. Never store plain-text passwords.
3. Disable public administrator registration.
4. Protect administrative API endpoints.
5. Implement CSRF protection for session-authenticated requests.
6. Configure CORS to allow only trusted frontend origins.
7. Use HTTPS in production.
8. Store secrets in environment variables.
9. Validate uploaded files and restrict file types and sizes.
10. Prevent unauthorized users from modifying portfolio data.
11. Configure secure cookies in production.
12. Validate all incoming data on the backend.

---

# 10. Deployment Requirements

The project should prioritize free-tier deployment.

## 10.1 Frontend

Suggested platform: Vercel or Netlify.

Requirements:

- Deploy React production build.
- Configure backend API URL through environment variables.
- Enable HTTPS.
- Configure SPA routing fallback.

## 10.2 Backend

Suggested platform: Render.

Requirements:

- Deploy Django application.
- Configure production environment variables.
- Use Gunicorn as the application server.
- Configure allowed hosts.
- Configure CORS and CSRF trusted origins.
- Run database migrations.
- Collect static files.

## 10.3 Database

Use SQLite during local development.

For production, evaluate the available hosting storage and database limitations before selecting a database.

**Important:** Render's free web services use ephemeral filesystems. SQLite data stored on the instance can be lost during restarts, redeployments, or instance replacement. Therefore, do not rely on ordinary local SQLite storage for persistent production data.

Preferred production options:

1. PostgreSQL with a suitable persistent free or low-cost provider.
2. SQLite with an appropriately configured persistent disk, if the hosting plan supports it.

Keep the application database configuration flexible so the database can be changed without rewriting application logic.

## 10.4 Media Storage

Project images, profile images, and resumes must use storage that persists across deployments.

Avoid relying on an ephemeral deployment filesystem for uploaded files.

---

# 11. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | Website should load efficiently. |
| NFR-02 | Interface should be responsive. |
| NFR-03 | Application should follow secure coding practices. |
| NFR-04 | Backend should use modular Django applications. |
| NFR-05 | Frontend components should be reusable. |
| NFR-06 | Website content should be dynamically manageable. |
| NFR-07 | API responses should follow consistent formats. |
| NFR-08 | Application should be maintainable and scalable. |
| NFR-09 | Website should support modern browsers. |
| NFR-10 | Deployment should be cost-effective. |

---

# 12. Suggested Project Structure

```text
portfolio/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── layouts/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── context/
│   │   ├── assets/
│   │   └── styles/
│   ├── public/
│   └── package.json
│
├── backend/
│   ├── config/
│   ├── apps/
│   │   ├── accounts/
│   │   ├── portfolio/
│   │   └── contact/
│   ├── media/
│   ├── manage.py
│   └── requirements.txt
│
├── .gitignore
├── README.md
└── .env.example
```

---

# 13. Development Phases

| Phase | Tasks |
|---|---|
| Phase 1 | Project setup and architecture |
| Phase 2 | Django backend and database models |
| Phase 3 | REST API development |
| Phase 4 | React public portfolio UI |
| Phase 5 | Authentication and admin dashboard |
| Phase 6 | Dynamic content management |
| Phase 7 | Frontend-backend integration |
| Phase 8 | Testing and security checks |
| Phase 9 | Deployment and documentation |

---

# 14. Testing Requirements

The following areas must be tested:

### Backend Testing
- Authentication and logout.
- Permission checks.
- CRUD operations.
- API validation.
- File uploads.
- Database operations.
- Contact form validation.

### Frontend Testing
- Navigation.
- Responsive layouts.
- API integration.
- Authentication state.
- Admin dashboard operations.
- Form validation.
- Error and loading states.

### Integration Testing
- React and Django communication.
- Session authentication.
- CSRF handling.
- Public and private API access.
- Production deployment configuration.

---

# 15. Acceptance Criteria

The project will be considered complete when:

1. The public portfolio is accessible through a deployed URL.
2. All major portfolio sections display correctly.
3. Visitors can access project descriptions and external links.
4. The administrator can securely log in.
5. Only the administrator can access the dashboard.
6. The administrator can perform CRUD operations on portfolio content.
7. Changes made in the dashboard appear on the public website.
8. Resume and project links work correctly.
9. The website works on desktop and mobile devices.
10. The application is deployed with appropriate persistent data and media storage.
11. No sensitive credentials are exposed in the frontend or GitHub repository.

---

# 16. Future Enhancements

These features are outside the initial scope but can be considered later:

- Dark mode.
- Blog and technical articles.
- Project search and filtering.
- Visitor analytics.
- SEO optimization.
- Custom domain.
- Contact email notifications.
- Project-specific detail pages.
- Admin activity logs.
- Testimonials and recommendations.

---

# 17. Final Project Vision

The final application should be a professional, lightweight, and fully dynamic personal portfolio.

The public website should communicate technical expertise and project experience effectively, while the administrator should have complete control over the content through a secure and intuitive dashboard.

The primary objective is to build a production-ready full-stack portfolio using React and Django that can be maintained independently without requiring code changes whenever portfolio information needs updating.

**End of Document**