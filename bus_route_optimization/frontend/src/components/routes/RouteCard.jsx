import React from 'react';
import { Bus, Trash2, Clock, Circle } from 'lucide-react';
import { ROUTE_STATUS } from '../../utils/constants';

const RouteCard = ({ route, onRemove, showRemove = false }) => {
  const getStatusColor = (status) => {
    switch (status) {
      case ROUTE_STATUS.ON_TIME: return 'bg-green-100 text-green-700';
      case ROUTE_STATUS.DELAYED: return 'bg-yellow-100 text-yellow-700';
      case ROUTE_STATUS.CANCELED: return 'bg-red-100 text-red-700';
      default: return 'bg-gray-100 text-gray-700';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case ROUTE_STATUS.ON_TIME: 
        return <Circle className="w-4 h-4 fill-green-500 text-green-500" />;
      case ROUTE_STATUS.DELAYED: 
        return <Clock className="w-4 h-4 fill-yellow-500 text-yellow-500" />;
      case ROUTE_STATUS.CANCELED: 
        return <Circle className="w-4 h-4 fill-red-500 text-red-500" />;
      default: 
        return <Circle className="w-4 h-4 fill-gray-500 text-gray-500" />;
    }
  };

  return (
    <div className="bg-white p-6 rounded-2xl shadow-lg border border-gray-200 transition-transform hover:scale-105 duration-200">
      <div className="flex items-start justify-between">
        <div>
          <div className="flex items-center space-x-2 mb-2">
            <Bus className="w-6 h-6 text-blue-600" />
            <h3 className="text-xl font-bold text-gray-800">{route.name}</h3>
          </div>
          <p className="text-sm text-gray-500">
            <span className="font-semibold text-gray-700">From:</span> {route.origin}
          </p>
          <p className="text-sm text-gray-500">
            <span className="font-semibold text-gray-700">To:</span> {route.destination}
          </p>
          <p className="mt-2 flex items-center space-x-2 text-sm">
            {getStatusIcon(route.status)}
            <span className={`px-2 py-1 rounded-full text-xs font-semibold ${getStatusColor(route.status)}`}>
              {route.status}
            </span>
          </p>
        </div>
        {showRemove && (
          <button 
            onClick={() => onRemove(route.id)} 
            className="p-2 text-red-500 hover:text-red-700 transition-colors"
          >
            <Trash2 className="w-5 h-5" />
          </button>
        )}
      </div>
    </div>
  );
};

export default RouteCard;