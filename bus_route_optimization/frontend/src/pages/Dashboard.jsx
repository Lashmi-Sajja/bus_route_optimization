import React from 'react';
import { Route, Clock, Plus, Target, Map, BarChart2 } from 'lucide-react';
import { useRoutes } from '../context/RouteContext';

const Dashboard = () => {
  const { routes } = useRoutes();

  const stats = [
    { name: 'Active Routes', value: routes.length, icon: Route, color: 'text-blue-500' },
    { name: 'Recent Bookings', value: 0, icon: Clock, color: 'text-yellow-500' },
    { name: 'Route Analytics', value: 'N/A', icon: BarChart2, color: 'text-green-500' },
  ];

  return (
    <div className="container mx-auto p-4">
      <h2 className="text-3xl font-bold text-gray-800 mb-6">Dashboard</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        {stats.map((stat, index) => (
          <div key={index} className="bg-white p-6 rounded-2xl shadow-xl border border-gray-200 flex flex-col items-center text-center">
            <div className={`p-3 rounded-full ${stat.color} bg-opacity-20`}>
              <stat.icon className="w-8 h-8" />
            </div>
            <p className="text-2xl font-bold text-gray-800 mt-2">{stat.value}</p>
            <p className="text-sm font-medium text-gray-500 mt-1">{stat.name}</p>
          </div>
        ))}
      </div>
      <div className="mt-8">
        <h3 className="text-2xl font-bold text-gray-800 mb-4">Your Quick Actions</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <div className="bg-blue-500 p-6 rounded-2xl shadow-lg text-white text-center cursor-pointer hover:bg-blue-600 transition-colors">
            <Plus className="w-8 h-8 mx-auto mb-2" />
            <p className="font-semibold">Add New Route</p>
          </div>
          <div className="bg-green-500 p-6 rounded-2xl shadow-lg text-white text-center cursor-pointer hover:bg-green-600 transition-colors">
            <Target className="w-8 h-8 mx-auto mb-2" />
            <p className="font-semibold">Optimize Route</p>
          </div>
          <div className="bg-yellow-500 p-6 rounded-2xl shadow-lg text-white text-center cursor-pointer hover:bg-yellow-600 transition-colors">
            <Map className="w-8 h-8 mx-auto mb-2" />
            <p className="font-semibold">Live Tracking</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;