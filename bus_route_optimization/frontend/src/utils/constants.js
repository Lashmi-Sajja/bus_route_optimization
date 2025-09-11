// Firebase configuration variables
export const firebaseConfig = JSON.parse(typeof __firebase_config !== 'undefined' ? __firebase_config : '{}');
export const appId = typeof __app_id !== 'undefined' ? __app_id : 'default-app-id';
export const initialAuthToken = typeof __initial_auth_token !== 'undefined' ? __initial_auth_token : null;

// Route status options
export const ROUTE_STATUS = {
  ON_TIME: 'On Time',
  DELAYED: 'Delayed',
  CANCELED: 'Canceled'
};

// Mock data for fallback
export const MOCK_ROUTES = [
  { id: 'mock1', name: 'Main Campus Loop', origin: 'Gate A', destination: 'Library', status: ROUTE_STATUS.ON_TIME },
  { id: 'mock2', name: 'City Center Express', origin: 'Gate B', destination: 'City Center', status: ROUTE_STATUS.DELAYED },
];