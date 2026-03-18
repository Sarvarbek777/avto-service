from django import forms
from django.contrib.gis import forms as gis_forms
from django.conf import settings
from django.utils.safestring import mark_safe


class LeafletMapsWidget(forms.Widget):
    """
    Custom widget for OpenStreetMap with Leaflet integration (100% FREE)
    """

    def __init__(self, attrs=None):
        default_attrs = {
            'map_width': 600,
            'map_height': 400,
        }
        if attrs:
            default_attrs.update(attrs)
        super().__init__(default_attrs)

    def render(self, name, value, attrs=None, renderer=None):
        if value is None:
            value = ''
        
        # Build the HTML directly
        html = f'''
        <style>
        .leaflet-maps-widget {{
            margin: 10px 0;
        }}
        .leaflet-maps-widget .map-container {{
            margin-bottom: 15px;
        }}
        .leaflet-maps-widget .coordinates-input {{
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            border: 1px solid #dee2e6;
        }}
        .leaflet-maps-widget .form-row {{
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 10px;
        }}
        .leaflet-maps-widget .form-row:last-child {{
            margin-bottom: 0;
        }}
        .leaflet-maps-widget .form-col {{
            display: flex;
            flex-direction: column;
            gap: 5px;
        }}
        .leaflet-maps-widget .form-col label {{
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }}
        .leaflet-maps-widget .form-control {{
            padding: 8px 12px;
            border: 1px solid #ced4da;
            border-radius: 4px;
            font-size: 14px;
        }}
        .leaflet-maps-widget .btn {{
            padding: 8px 16px;
            font-size: 14px;
            border-radius: 4px;
            border: 1px solid transparent;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
        }}
        .leaflet-maps-widget .btn-secondary {{
            color: #fff;
            background-color: #6c757d;
            border-color: #6c757d;
        }}
        .leaflet-maps-widget .btn-secondary:hover {{
            background-color: #5a6268;
            border-color: #545b62;
        }}
        </style>
        <div class="leaflet-maps-widget">
            <div class="map-container">
                <div id="leaflet-map-{name}" 
                     style="width: {self.attrs.get('map_width', 600)}px; height: {self.attrs.get('map_height', 400)}px; border: 1px solid #ccc;">
                </div>
            </div>
            
            <div class="coordinates-input" style="margin-top: 10px;">
                <div class="form-row">
                    <div class="form-col">
                        <label for="{name}_lat">Latitude:</label>
                        <input type="text" 
                               id="{name}_lat" 
                               name="{name}_lat" 
                               class="form-control" 
                               placeholder="Enter latitude"
                               style="width: 200px;">
                    </div>
                    <div class="form-col">
                        <label for="{name}_lon">Longitude:</label>
                        <input type="text" 
                               id="{name}_lon" 
                               name="{name}_lon" 
                               class="form-control" 
                               placeholder="Enter longitude"
                               style="width: 200px;">
                    </div>
                </div>
                
                <div class="form-row" style="margin-top: 10px;">
                    <div class="form-col">
                        <label for="{name}_address">Address:</label>
                        <input type="text" 
                               id="{name}_address" 
                               name="{name}_address" 
                               class="form-control" 
                               placeholder="Enter address"
                               style="width: 400px;">
                    </div>
                    <div class="form-col">
                        <button type="button" 
                                id="{name}_geocode" 
                                class="btn btn-secondary"
                                style="margin-left: 10px;">
                            Find Address
                        </button>
                    </div>
                </div>
                
                <!-- Hidden field for the actual PointField value -->
                <input type="hidden" 
                       id="{name}" 
                       name="{name}" 
                       value="{value}">
            </div>
        </div>

        <script>
        document.addEventListener('DOMContentLoaded', function() {{
            // Wait for Leaflet to load
            if (typeof L === 'undefined') {{
                setTimeout(() => initializeLeafletMap('{name}', 41.2995, 69.2401, 10), 1000);
            }} else {{
                initializeLeafletMap('{name}', 41.2995, 69.2401, 10);
            }}
        }});

        let leafletMaps = {{}};

        function initializeLeafletMap(fieldName, defaultLat, defaultLon, defaultZoom) {{
            const mapId = `leaflet-map-${{fieldName}}`;
            const latInput = document.getElementById(`${{fieldName}}_lat`);
            const lonInput = document.getElementById(`${{fieldName}}_lon`);
            const addressInput = document.getElementById(`${{fieldName}}_address`);
            const hiddenInput = document.getElementById(fieldName);
            const geocodeBtn = document.getElementById(`${{fieldName}}_geocode`);
            
            // Initialize map
            const map = L.map(mapId).setView([defaultLat, defaultLon], defaultZoom);
            
            // Add OpenStreetMap tiles
            L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            }}).addTo(map);
            
            // Create a marker
            const marker = L.marker([defaultLat, defaultLon], {{
                draggable: true
            }}).addTo(map);
            
            // Create popup
            const popup = L.popup();
            
            // Store map reference
            leafletMaps[fieldName] = {{
                map: map,
                marker: marker,
                popup: popup,
                latInput: latInput,
                lonInput: lonInput,
                addressInput: addressInput,
                hiddenInput: hiddenInput
            }};
            
            // Handle map clicks
            map.on('click', function(e) {{
                updateLocation(fieldName, e.latlng.lat, e.latlng.lng);
            }});
            
            // Handle marker drag
            marker.on('dragend', function(e) {{
                const latlng = e.target.getLatLng();
                updateLocation(fieldName, latlng.lat, latlng.lng);
            }});
            
            // Handle geocoding button click
            if (geocodeBtn) {{
                geocodeBtn.addEventListener('click', function() {{
                    const address = addressInput.value.trim();
                    if (address) {{
                        geocodeAddress(fieldName, address);
                    }}
                }});
            }}
            
            // Handle coordinate input changes
            if (latInput) {{
                latInput.addEventListener('change', function() {{
                    const lat = parseFloat(latInput.value);
                    const lng = parseFloat(lonInput.value);
                    if (!isNaN(lat) && !isNaN(lng)) {{
                        updateLocation(fieldName, lat, lng);
                    }}
                }});
            }}
            
            if (lonInput) {{
                lonInput.addEventListener('change', function() {{
                    const lat = parseFloat(latInput.value);
                    const lng = parseFloat(lonInput.value);
                    if (!isNaN(lat) && !isNaN(lng)) {{
                        updateLocation(fieldName, lat, lng);
                    }}
                }});
            }}
            
            // Load existing location if available
            if (hiddenInput && hiddenInput.value) {{
                try {{
                    const coords = JSON.parse(hiddenInput.value);
                    if (coords && coords.coordinates) {{
                        const [lng, lat] = coords.coordinates;
                        updateLocation(fieldName, lat, lng);
                    }}
                }} catch (e) {{
                    console.log('Could not parse existing location:', e);
                }}
            }}
        }}

        function updateLocation(fieldName, lat, lng) {{
            const mapData = leafletMaps[fieldName];
            if (!mapData) return;
            
            // Update marker position
            mapData.marker.setLatLng([lat, lng]);
            mapData.map.setView([lat, lng], mapData.map.getZoom());
            
            // Update input fields
            if (mapData.latInput) mapData.latInput.value = lat.toFixed(6);
            if (mapData.lonInput) mapData.lonInput.value = lng.toFixed(6);
            
            // Update hidden field with PointField format
            const pointData = {{
                type: 'Point',
                coordinates: [lng, lat]
            }};
            if (mapData.hiddenInput) {{
                mapData.hiddenInput.value = JSON.stringify(pointData);
            }}
            
            // Reverse geocoding to get address
            fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${{lat}}&lon=${{lng}}`)
                .then(response => response.json())
                .then(data => {{
                    if (data && data.display_name && mapData.addressInput) {{
                        mapData.addressInput.value = data.display_name;
                        mapData.popup.setContent(data.display_name);
                        mapData.popup.setLatLng([lat, lng]);
                        mapData.popup.openOn(mapData.map);
                    }}
                }})
                .catch(error => {{
                    console.log('Reverse geocoding error:', error);
                }});
        }}

        function geocodeAddress(fieldName, address) {{
            const mapData = leafletMaps[fieldName];
            if (!mapData) return;
            
            fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${{encodeURIComponent(address)}}&limit=1`)
                .then(response => response.json())
                .then(data => {{
                    if (data && data.length > 0) {{
                        const lat = parseFloat(data[0].lat);
                        const lng = parseFloat(data[0].lon);
                        updateLocation(fieldName, lat, lng);
                    }} else {{
                        alert('Address not found');
                    }}
                }})
                .catch(error => {{
                    alert('Error finding address: ' + error.message);
                }});
        }}
        </script>
        '''
        
        return mark_safe(html)

    class Media:
        css = {
            'all': (
                'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',
            )
        }
        js = (
            'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',
        )