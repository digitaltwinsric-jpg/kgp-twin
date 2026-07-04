// GeoJSON FeatureCollection for IIT KGP Hostels
// Compatible with Cesium.GeoJsonDataSource.load()

export const buildings = {
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "id": "Building_A",
      "properties": {
        "name": "Ladies Hostel 1",
        "type": "hostel",
        "height": 15
      },
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [87.3085, 22.3200],
            [87.3090, 22.3200],
            [87.3090, 22.3195],
            [87.3085, 22.3195],
            [87.3085, 22.3200]
          ]
        ]
      }
    },
    {
      "type": "Feature",
      "id": "Building_B",
      "properties": {
        "name": "Ladies Hostel 2",
        "type": "hostel",
        "height": 18
      },
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [87.3100, 22.3205],
            [87.3108, 22.3205],
            [87.3108, 22.3198],
            [87.3100, 22.3198],
            [87.3100, 22.3205]
          ]
        ]
      }
    },
    {
      "type": "Feature",
      "id": "Building_C",
      "properties": {
        "name": "Technology Hall",
        "type": "academic",
        "height": 22
      },
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [87.3095, 22.3188],
            [87.3105, 22.3188],
            [87.3105, 22.3180],
            [87.3095, 22.3180],
            [87.3095, 22.3188]
          ]
        ]
      }
    }
  ]
}

export const CAMPUS_CENTER = {
  longitude: 87.3097,
  latitude: 22.3193
}

export const BUILDING_COLORS = {
  normal: { red: 0, green: 0.8, blue: 0.5, alpha: 0.7 },
  alert: { red: 1, green: 0.2, blue: 0.4, alpha: 0.8 },
  flood: { red: 0.1, green: 0.5, blue: 1, alpha: 0.5 }
}
