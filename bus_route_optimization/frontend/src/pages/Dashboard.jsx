import React from 'react';
import { Route, Clock, Plus, Target, Map, BarChart2 } from 'lucide-react';
import { useRoutes } from '../context/RouteContext';
import { useAuth } from '../context/AuthContext';
import Button from '../components/common/Button';
import Skeleton from '../components/common/Skeleton';
import AnalyticsChart from '../components/dashboard/AnalyticsChart';
import StatCard from '../components/dashboard/StatCard'; // New import
import styles from './Dashboard.module.css'; // New import

const Dashboard = () => {
  const { routes } = useRoutes();
  const { loading } = useAuth();

  const stats = [
    { name: 'Active Routes', value: routes.length, icon: Route, color: 'text-primary' },
    { name: 'Recent Bookings', value: 0, icon: Clock, color: 'text-yellow-500' },
    { name: 'Route Analytics', value: 'No data', icon: BarChart2, color: 'text-success' },
  ];

  return (
    <div className={styles.dashboardContainer}>
      <h2 className={styles.sectionTitle}>Dashboard Overview</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        {loading ? (
          <>
            <Skeleton className="h-32" />
            <Skeleton className="h-32" />
            <Skeleton className="h-32" />
          </>
        ) : (
          stats.map((stat, index) => (
            <StatCard
              key={index}
              name={stat.name}
              value={stat.value}
              icon={stat.icon}
              color={stat.color}
            />
          ))
        )}
      </div>
      <div className="mt-8">
        <h3 className={styles.sectionTitle}>Route Analytics</h3>
        <div className="bg-white p-6 rounded-md shadow-md">
          <AnalyticsChart />
        </div>
      </div>
      <div className="mt-8">
        <h3 className={styles.sectionTitle}>Your Quick Actions</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <Button icon={Plus}>Add New Route</Button>
          <Button icon={Target} variant="secondary">Optimize Route</Button>
          <Button icon={Map} variant="secondary">Live Tracking</Button>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;