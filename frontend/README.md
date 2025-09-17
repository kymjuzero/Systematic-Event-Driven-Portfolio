# BAI Funds Financial Analytics Dashboard - Frontend

React-based frontend application for the BAI Funds Financial Analytics Dashboard.

## Quick Start

1. **Install dependencies**:
   ```bash
   npm install
   ```

2. **Start development server**:
   ```bash
   npm run dev
   ```

3. **Access dashboard**:
   - Open browser: http://localhost:5173

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## File Structure

```
frontend/
├── src/
│   ├── App.jsx              # Main dashboard component
│   ├── App.css              # Global styles and BAI Funds branding
│   ├── main.jsx             # React application entry point
│   ├── assets/              # Images and static assets
│   └── components/          # Reusable UI components
├── public/                  # Static files
├── package.json             # Dependencies and scripts
├── vite.config.js           # Vite configuration
└── index.html               # HTML template
```

## Features

- **Responsive Design**: Works on desktop and mobile
- **Dark/Light Mode**: Theme switching with BAI Funds branding
- **Interactive Charts**: Financial visualizations using Recharts
- **File Upload**: Drag-and-drop file upload interface
- **Real-time Data**: Live updates from backend API

## Technology Stack

- **React 18**: Modern component-based UI
- **Vite**: Fast build tool and dev server
- **Tailwind CSS**: Utility-first CSS framework
- **Recharts**: Professional charting library
- **Lucide React**: Modern icon library

## Configuration

### API Endpoint
The frontend connects to the backend API. If backend runs on different port:

```javascript
// In App.jsx, update API_BASE_URL
const API_BASE_URL = 'http://localhost:5001/api';  // Change port here
```

### Development Server Port
To change frontend port:

```bash
npm run dev -- --port 3000
```

## Styling

The application uses Tailwind CSS with custom BAI Funds branding:
- Primary colors: BAI Funds blue (#1e40af) and light blue (#3b82f6)
- Dark mode: Professional dark theme
- Typography: Clean, readable fonts
- Layout: Responsive grid system

## Components

### Main Components
- `App.jsx`: Main dashboard with tab navigation
- Tab content for each section (Overview, Factor Analysis, etc.)

### UI Components
- Cards: Data display containers
- Tabs: Navigation between sections
- Charts: Financial data visualizations
- Upload: File upload interface

## Development Tips

1. **Hot Reload**: Changes automatically reload in browser
2. **Browser DevTools**: Use React Developer Tools extension
3. **Console**: Check browser console for errors
4. **Network Tab**: Monitor API calls to backend

## Customization

### Adding New Charts
```jsx
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

// Add to your component
<ResponsiveContainer width="100%" height={300}>
  <LineChart data={yourData}>
    <CartesianGrid strokeDasharray="3 3" />
    <XAxis dataKey="name" />
    <YAxis />
    <Tooltip />
    <Line type="monotone" dataKey="value" stroke="#3b82f6" />
  </LineChart>
</ResponsiveContainer>
```

### Adding New Tabs
```jsx
// In App.jsx, add to tabs array
const tabs = [
  // ... existing tabs
  { id: 'new-tab', label: 'New Tab', icon: YourIcon, badge: '9' }
];

// Add corresponding content in renderTabContent function
```

## Troubleshooting

### Common Issues

1. **npm install fails**: Clear cache with `npm cache clean --force`
2. **Port in use**: Vite will use next available port automatically
3. **API errors**: Ensure backend is running on port 5000
4. **Styling issues**: Check Tailwind CSS classes are correct

### Performance

- Use React DevTools Profiler to identify slow components
- Lazy load components if needed
- Optimize images in assets folder
- Use production build for performance testing

