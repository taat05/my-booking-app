# ProBook - Appointment Booking System PRD

## Original Problem Statement
Build a modern, lightweight appointment booking system for small businesses (barbers, nail studios, consultants) with embeddable booking widget, admin dashboard, and calendar with drag & drop.

## Architecture
- **Frontend**: React + Tailwind CSS + Shadcn UI (dark "Midnight Slate" theme)
- **Backend**: FastAPI (Python) with JWT auth
- **Database**: MongoDB (Motor async driver)
- **Calendar DnD**: @dnd-kit/core
- **Fonts**: Manrope (headings), JetBrains Mono (mono)

## User Personas
1. **Business Owner (Admin)**: Manages services, views/edits appointments, configures widget
2. **Customer**: Books appointments via embeddable widget

## Core Requirements
- JWT-based authentication
- Single business (not multi-tenant)
- No email notifications
- Dark modern theme
- Drag & drop calendar rescheduling

## What's Been Implemented (Feb 2026)
- [x] JWT authentication (register/login)
- [x] Service CRUD (name, duration, price, buffer time, color, active toggle)
- [x] Appointment CRUD with status management (confirmed/pending/cancelled)
- [x] Weekly calendar view with drag & drop rescheduling (dnd-kit)
- [x] Business settings (name, description, working hours per day, widget config)
- [x] Dashboard with stats cards and today's/upcoming appointments
- [x] Embeddable booking widget (3-step flow: service → date/time → details → confirm)
- [x] Widget preview page with embed code (iframe + script snippet)
- [x] Slot availability engine (respects working hours, existing bookings, buffer times)
- [x] Full responsive design with mobile sidebar toggle

## API Endpoints (all prefixed /api)
- Auth: POST /auth/register, /auth/login, GET /auth/me
- Services: GET/POST /services, GET/PUT/DELETE /services/{id}
- Appointments: GET/POST /appointments, PUT/DELETE /appointments/{id}, PATCH /appointments/{id}/status
- Settings: GET/PUT /settings
- Widget (public): GET /widget/services, /widget/settings, /widget/slots, POST /widget/book
- Dashboard: GET /dashboard/stats

## Testing Results
- Backend: 100% (20/20 endpoints tested)
- Frontend: 100% (all flows verified including full E2E booking flow)

## Prioritized Backlog
### P0 (Next)
- Email notifications (SendGrid/Resend integration)
- Multi-tenant support

### P1
- Recurring appointments
- Customer management (list past customers)
- Monthly calendar view
- Day view in calendar

### P2
- Analytics dashboard (revenue, booking trends)
- Staff/employee management (multiple calendars)
- Automated reminders (SMS/email)
- Payment integration (Stripe)
- Custom booking form fields
- Widget theming beyond colors (fonts, layout)

## Next Tasks
1. Add email confirmation for bookings
2. Monthly/day calendar views
3. Customer list/management page
4. Analytics with Recharts
