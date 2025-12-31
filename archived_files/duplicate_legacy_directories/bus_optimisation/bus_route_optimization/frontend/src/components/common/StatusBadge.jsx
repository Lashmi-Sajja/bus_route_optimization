import React from 'react';
import styles from './StatusBadge.module.css';
import { ROUTE_STATUS } from '../../utils/constants';

const StatusBadge = ({ status }) => {
  const getStatusClass = () => {
    if (status === ROUTE_STATUS.ON_TIME) return styles.ontime;
    if (status === ROUTE_STATUS.DELAYED) return styles.delayed;
    if (status === ROUTE_STATUS.CANCELED) return styles.canceled;
    return styles.unknown;
  };

  return (
    <span className={`${styles.statusBadge} ${getStatusClass()}`}>
      {status}
    </span>
  );
};

export default StatusBadge;
