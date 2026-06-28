import { ref } from 'vue'

const STORAGE_KEY = 'tcia_theme'
const DEFAULT_THEME = 'blue'

// Reactive singleton — shared across all components that call useTheme()
const currentTheme = ref(localStorage.getItem(STORAGE_KEY) || DEFAULT_THEME)

// Maps internal value → CSS class on <body>
const THEME_CLASS_MAP = {
  blue: 'theme-blue',
  cyan: 'theme-medical',
  dark: 'theme-dark',
}

function applyTheme(theme) {
  // Remove all theme classes
  document.body.classList.remove('theme-blue', 'theme-medical', 'theme-dark')
  // Add the matching class
  const cls = THEME_CLASS_MAP[theme]
  if (cls) {
    document.body.classList.add(cls)
  }
}

// Apply on init (before Vue mounts)
applyTheme(currentTheme.value)

export function useTheme() {
  function setTheme(theme) {
    currentTheme.value = theme
    applyTheme(theme)
  }

  function saveTheme() {
    localStorage.setItem(STORAGE_KEY, currentTheme.value)
  }

  function resetTheme() {
    setTheme(DEFAULT_THEME)
    localStorage.removeItem(STORAGE_KEY)
  }

  return {
    /** Current theme value: 'blue' | 'cyan' | 'dark' */
    currentTheme,
    /** Immediately switch theme (applies CSS, does NOT persist) */
    setTheme,
    /** Persist current theme to localStorage */
    saveTheme,
    /** Reset to blue (applies + clears localStorage) */
    resetTheme,
  }
}
