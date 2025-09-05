import React from 'react';
import { Route, Clock, Plus, Target, Map, BarChart2 } from 'lucide-react';
import { useRoutes } from '../context/RouteContext';
import { useAuth } from '../context/AuthContext';
import Button from '../components/common/Button';
import Skeleton from '../components/common/Skeleton';
import AnalyticsChart from '../components/dashboard/AnalyticsChart';

const Dashboard = () => {
  const { routes } = useRoutes();
  const { loading } = useAuth();

  const stats = [
    { name: 'Active Routes', value: routes.length, icon: Route, color: 'text-primary' },
    { name: 'Recent Bookings', value: 0, icon: Clock, color: 'text-yellow-500' },
    { name: 'Route Analytics', value: 'No data', icon: BarChart2, color: 'text-success' },
  ];

  return (
    <div className="container mx-auto p-4">
      <h2 className="text-h2 font-bold text-neutral-300 mb-6">Dashboard</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        {loading ? (
          <>
            <Skeleton className="h-32" />
            <Skeleton className="h-32" />
            <Skeleton className="h-32" />
          </>
        ) : (
          stats.map((stat, index) => (
            <div key={index} className="bg-white p-6 rounded-md shadow-md flex flex-col items-center text-center transition-transform duration-200 ease-in-out hover:scale-105">
              <div className={`p-3 rounded-full ${stat.color} bg-opacity-20`}>
                <stat.icon className="w-8 h-8" />
              </div>
              <p className="text-h3 font-bold text-neutral-300 mt-2">{stat.value}</p>
              <p className="text-body font-medium text-neutral-300 mt-1">{stat.name}</p>
            </div>
          ))
        )}
      </div>
      <div className="mt-8">
        <h3 className="text-h3 font-bold text-neutral-300 mb-4">Route Analytics</h3>
        <div className="bg-white p-6 rounded-md shadow-md">
          <AnalyticsChart />
        </div>
      </div>
      <div className="mt-8">
        <h3 className="text-h3 font-bold text-neutral-300 mb-4">Your Quick Actions</h3>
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