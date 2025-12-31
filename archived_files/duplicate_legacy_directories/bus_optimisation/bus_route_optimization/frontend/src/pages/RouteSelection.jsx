import React, { useState } from 'react';
import { Plus, Map } from 'lucide-react';
import { useRoutes } from '../context/RouteContext';
import RouteCard from '../components/routes/RouteCard';
import Modal from '../components/common/Modal';
import Button from '../components/common/Button';
import { ROUTE_STATUS } from '../utils/constants';
import styles from './RouteSelection.module.css';
import SearchBar from '../components/common/SearchBar';

const RouteSelection = () => {
  const { routes, addRoute, deleteRoute } = useRoutes();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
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

  const filteredRoutes = routes.filter(route => 
    route.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="container mx-auto p-4">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-h2 font-bold text-neutral-300">Available Routes</h2>
        <Button onClick={() => setIsModalOpen(true)} icon={Plus}>
          Add Route
        </Button>
      </div>
      
      <SearchBar onSearch={setSearchTerm} />

      <div className={styles.cardGrid}>
        {filteredRoutes.length > 0 ? (
          filteredRoutes.map((route) => (
            <RouteCard 
              key={route.id} 
              route={route} 
              onRemove={deleteRoute} 
              showRemove={true} 
            />
          ))
        ) : (
          <div className="text-center col-span-full">
            <Map className="mx-auto h-24 w-24 text-neutral-300" />
            <h3 className="mt-4 text-h3 font-semibold text-neutral-300">No routes found</h3>
            <p className="mt-1 text-body text-neutral-300">Try adjusting your search or add a new route.</p>
            <div className="mt-6">
              <Button onClick={() => setIsModalOpen(true)} icon={Plus}>
                Add Route
              </Button>
            </div>
          </div>
        )}
      </div>
      
      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Add New Route">
        <div className="space-y-4">
          <input
            type="text"
            placeholder="Route Name (e.g., Downtown Express)"
            value={newRoute.name}
            onChange={(e) => setNewRoute({ ...newRoute, name: e.target.value })}
            className={styles.formInput}
          />
          <input
            type="text"
            placeholder="Origin (e.g., Main Campus)"
            value={newRoute.origin}
            onChange={(e) => setNewRoute({ ...newRoute, origin: e.target.value })}
            className={styles.formInput}
          />
          <input
            type="text"
            placeholder="Destination (e.g., City Center)"
            value={newRoute.destination}
            onChange={(e) => setNewRoute({ ...newRoute, destination: e.target.value })}
            className={styles.formInput}
          />
          <select
            value={newRoute.status}
            onChange={(e) => setNewRoute({ ...newRoute, status: e.target.value })}
            className={styles.formInput}
          >
            <option value={ROUTE_STATUS.ON_TIME}>On Time</option>
            <option value={ROUTE_STATUS.DELAYED}>Delayed</option>
            <option value={ROUTE_STATUS.CANCELED}>Canceled</option>
          </select>
          <Button onClick={handleAddRoute} fullWidth>
            Add Route
          </Button>
        </div>
      </Modal>
    </div>
  );
};

export default RouteSelection;