import React from 'react';
import styles from './StatCard.module.css';

const StatCard = ({ name, value, icon: Icon, color }) => {
  return (
    <div className={styles.statCard}>
      <div className={`${styles.iconContainer} ${color} bg-opacity-20`}>
        <Icon className="w-8 h-8" />
      </div>
      <p className={styles.statValue}>{value}</p>
      <p className={styles.statName}>{name}</p>
    </div>
  );
};

export default StatCard;
