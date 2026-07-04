// Demo playback events for investor presentation
// Timeline: 45 seconds total

export const DEMO_EVENTS = [
  {
    time: 0,
    type: 'init',
    message: 'System initialized - All buildings nominal',
    data: null
  },
  {
    time: 15,
    type: 'energy_anomaly',
    building_id: 'Building_A',
    message: 'Energy anomaly detected in Ladies Hostel 1',
    data: {
      sensor_id: 'smart_meter_A',
      value: 5000,
      prediction: {
        is_anomaly: true,
        anomaly_score: 0.92,
        building_id: 'Building_A'
      }
    }
  },
  {
    time: 30,
    type: 'flood',
    building_id: 'Building_B',
    message: 'Flood warning: Rising water levels at Ladies Hostel 2',
    data: {
      sensor_id: 'rain_gauge_01',
      value: 320,
      prediction: {
        risk_score: 0.85,
        depth: 1.2,
        building_id: 'Building_B'
      }
    }
  }
];

export const DEMO_TIMELINE = {
  totalDuration: 45,
  events: DEMO_EVENTS
};
