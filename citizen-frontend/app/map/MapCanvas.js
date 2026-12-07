"use client";

import "leaflet/dist/leaflet.css";
import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";

const KISII_CENTER = [-0.68174, 34.76666];

const colourFor = (status) => {
  if (["RESOLVED", "CLOSED"].includes(status)) return "#187a58";
  if (["IN_PROGRESS", "ASSIGNED", "ACKNOWLEDGED", "INSPECTION_IN_PROGRESS", "AWAITING_EXTERNAL_AGENCY", "RESOLUTION_SUBMITTED", "AWAITING_CITIZEN_VERIFICATION", "ESCALATED"].includes(status)) {
    return "#b08a2e";
  }
  return "#9c654d";
};

const label = (status) => String(status || "").replace(/_/g, " ").toLowerCase();

/** Leaflet canvas, loaded client-side only. */
export default function MapCanvas({ reports }) {
  return (
    <MapContainer
      center={KISII_CENTER}
      zoom={11}
      scrollWheelZoom
      style={{ height: 520, width: "100%" }}
      className="z-0 rounded-2xl border border-[#e0e9e2]"
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {reports.map((report) => (
        <CircleMarker
          key={report.id}
          center={[report.latitude, report.longitude]}
          radius={report.priority === "CRITICAL" || report.priority === "URGENT" ? 11 : 8}
          pathOptions={{
            color: colourFor(report.status),
            fillColor: colourFor(report.status),
            fillOpacity: 0.75,
            weight: 2,
          }}
        >
          <Popup>
            <div className="text-sm">
              <p className="font-semibold">{report.subCategory || report.category}</p>
              <p className="mt-1 text-xs text-gray-600">
                {report.ward || "Ward not set"} · {label(report.status)}
              </p>
              <p className="mt-1 text-xs text-gray-600">
                {new Date(report.createdAt).toLocaleDateString("en-KE", {
                  day: "numeric",
                  month: "short",
                  year: "numeric",
                })}
                {report.corroborationCount > 0
                  ? ` · ${report.corroborationCount} neighbour confirmation(s)`
                  : ""}
              </p>
            </div>
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
  );
}
