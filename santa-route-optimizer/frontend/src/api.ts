// Empty means same origin (local and Windows use). Hosted builds set VITE_API_BASE_URL.
export const API=(import.meta.env.VITE_API_BASE_URL??'').replace(/\/+$/,'')
