from sklearn.cluster import DBSCAN
from haversine import haversine
from sqlalchemy import select
from app.models.incident import Incident
import numpy as np

class AnalyticsService:
    @staticmethod
    async def get_heatmap(db):
        result = await db.execute(select(Incident.lat, Incident.lon).where(
            Incident.lat.is_not(None), Incident.lon.is_not(None)
        ))
        coords = result.all()
        if not coords:
            return {"clusters": [], "anomalies": []}

        # DBSCAN clustering
        points = np.array([(lat, lon) for lat, lon in coords])
        kms_per_radian = 6371.0088
        eps_km = 2.0  # cluster radius in km
        db = DBSCAN(eps=eps_km/kms_per_radian, min_samples=3, metric='haversine').fit(np.radians(points))
        
        clusters = []
        for label in set(db.labels_):
            if label == -1:  # noise = potential anomaly
                continue
            cluster_points = points[db.labels_ == label].tolist()
            clusters.append({
                "center": [float(np.mean(points[db.labels_ == label], axis=0)[0]),
                           float(np.mean(points[db.labels_ == label], axis=0)[1])],
                "count": len(cluster_points),
                "radius_km": max(haversine((lat1, lon1), (lat2, lon2)) 
                               for lat1, lon1 in cluster_points 
                               for lat2, lon2 in cluster_points) / 2
            })

        # Anomalies = noise points or sudden spikes
        anomalies = points[db.labels_ == -1].tolist()

        return {"clusters": clusters, "anomalies": [{"lat": float(p[0]), "lon": float(p[1])} for p in anomalies]}
