import React from 'react';
import { Bus, Trash2 } from 'lucide-react';
import styles from './RouteCard.module.css';
import StatusBadge from '../common/StatusBadge';

const RouteCard = ({ route, onRemove, showRemove = false }) => {
  return (
    <div className={styles.routeCard}>
      <div className={styles.routeHeader}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Bus style={{ color: 'var(--primary-blue)' }} />
          <h3 style={{ fontSize: 'var(--font-secondary-heading)', fontWeight: 600 }}>{route.name}</h3>
        </div>
        {showRemove && (
          <button 
            onClick={() => onRemove(route.id)} 
            style={{ color: 'var(--error-red)' }}
          >
            <Trash2 />
          </button>
        )}
      </div>
      <div>
        <p>
          <span style={{ fontWeight: 600 }}>From:</span> {route.origin}
        </p>
        <p>
          <span style={{ fontWeight: 600 }}>To:</span> {route.destination}
        </p>
      </div>
      <div>
        <StatusBadge status={route.status} />
      </div>
    </div>
  );
};

export default RouteCard;