import React, { useState } from 'react';
import { Plus } from 'lucide-react';
import { useRoutes } from '../context/RouteContext';
import RouteCard from '../components/routes/RouteCard';
import Modal from '../components/common/Modal';
import { ROUTE_STATUS } from '../utils/constants';

const RouteSelection = () => {
  const { routes, addRoute, deleteRoute } = useRoutes();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [newRoute, setNewRoute] = useState({ 
    name: '', 
    origin: '', 
    destination: '', 
    status: ROUTE_STATUS.ON_TIME 
  });

  const handleAddRoute = () => {
    if (newRoute.name && newRoute.origin && newRoute.destination) {
      addRoute(newRoute);
      setNewRoute({ name: '', origin: '', destination: '', status: ROUTE_STATUS.ON_TIME });
      setIsModalOpen(false);
    }
  };

  return (
    <div className="container mx-auto p-4">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-3xl font-bold text-gray-800">Available Routes</h2>
        <button 
          onClick={() => setIsModalOpen(true)} 
          className="flex items-center space-x-2 py-2 px-4 rounded-xl bg-blue-600 text-white shadow-lg hover:bg-blue-700 transition-colors"
        >
          <Plus className="w-5 h-5" />
          <span className="font-medium">Add Route</span>
        </button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {routes.length > 0 ? (
          routes.map((route) => (
            <RouteCard 
              key={route.id} 
              route={route} 
              onRemove={deleteRoute} 
              showRemove={true} 
            />
          ))
        ) : (
          <p className="text-center text-gray-500 col-span-full">
            No routes available. Add one to get started!
          </p>
        )}
      </div>
      
      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Add New Route">
        <div className="space-y-4">
          <input
            type="text"
            placeholder="Route Name (e.g., Downtown Express)"
            value={newRoute.name}
            onChange={(e) => setNewRoute({ ...newRoute, name: e.target.value })}
            className="w-full px-4 py-2 border rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          />
          <input
            type="text"
            placeholder="Origin (e.g., Main Campus)"
            value={newRoute.origin}
            onChange={(e) => setNewRoute({ ...newRoute, origin: e.target.value })}
            className="w-full px-4 py-2 border rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          />
          <input
            type="text"
            placeholder="Destination (e.g., City Center)"
            value={newRoute.destination}
            onChange={(e) => setNewRoute({ ...newRoute, destination: e.target.value })}
            className="w-full px-4 py-2 border rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          />
          <select
            value={newRoute.status}
            onChange={(e) => setNewRoute({ ...newRoute, status: e.target.value })}
            className="w-full px-4 py-2 border rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            <option value={ROUTE_STATUS.ON_TIME}>On Time</option>
            <option value={ROUTE_STATUS.DELAYED}>Delayed</option>
            <option value={ROUTE_STATUS.CANCELED}>Canceled</option>
          </select>
          <button 
            onClick={handleAddRoute} 
            className="w-full py-2 px-4 rounded-xl text-white bg-blue-600 hover:bg-blue-700 transition-colors"
          >
            Add Route
          </button>
        </div>
      </Modal>
    </div>
  );
};

export default RouteSelection;