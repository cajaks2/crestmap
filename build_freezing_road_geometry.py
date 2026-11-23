"""Build compact road paths for freezing contours from an OSM Overpass JSON export.

Usage: python3 build_freezing_road_geometry.py INPUT.json [OUTPUT.json]
The input must contain OSM ways with node IDs and full geometry (Overpass `out geom`).
"""

import argparse
from collections import defaultdict
import heapq
import json
import math
from pathlib import Path


ROAD_KEYS = {
    "Angeles Crest Highway": "crest",
    "Angeles Forest Highway": "forest",
    "Big Tujunga Canyon Road": "big_tujunga",
    "Upper Big Tujunga Canyon Road": "upper_big_tujunga",
    "Glendora Mountain Road": "glendora_mountain",
    "Glendora Ridge Road": "glendora_ridge",
    "San Gabriel Canyon Road": "highway_39",
    "Mount Baldy Road": "mount_baldy",
}


def line_length(points):
    return sum(
        math.hypot(
            (b[0] - a[0]) * 111_200,
            (b[1] - a[1]) * 111_200 * math.cos(math.radians(a[0])),
        )
        for a, b in zip(points, points[1:])
    )


def stitch_ways(ways):
    """Follow each connected named-road component between its end nodes."""
    graph = defaultdict(list)
    for index, way in enumerate(ways):
        first, last = way["nodes"][0], way["nodes"][-1]
        points = [(point["lat"], point["lon"]) for point in way["geometry"]]
        distance = line_length(points)
        graph[first].append((last, index, distance))
        graph[last].append((first, index, distance))

    unseen = set(graph)
    paths = []
    while unseen:
        start = next(iter(unseen))
        component = {start}
        stack = [start]
        unseen.remove(start)
        while stack:
            node = stack.pop()
            for neighbor, _index, _distance in graph[node]:
                if neighbor not in component:
                    component.add(neighbor)
                    unseen.remove(neighbor)
                    stack.append(neighbor)
        ends = [node for node in component if len(graph[node]) == 1]
        if len(ends) != 2:
            continue
        first, last = ends
        distances = {first: 0.0}
        previous = {}
        queue = [(0.0, first)]
        while queue:
            distance, node = heapq.heappop(queue)
            if distance != distances[node]:
                continue
            if node == last:
                break
            for neighbor, index, edge_length in graph[node]:
                candidate = distance + edge_length
                if candidate < distances.get(neighbor, math.inf):
                    distances[neighbor] = candidate
                    previous[neighbor] = (node, index)
                    heapq.heappush(queue, (candidate, neighbor))
        if last not in previous:
            continue
        edges = []
        node = last
        while node != first:
            parent, index = previous[node]
            edges.append((parent, index))
            node = parent
        edges.reverse()
        points = []
        for parent, index in edges:
            way = ways[index]
            segment = [(point["lat"], point["lon"]) for point in way["geometry"]]
            if way["nodes"][0] != parent:
                segment.reverse()
            points.extend(segment if not points else segment[1:])
        paths.append(points)
    return paths


def simplify(points, tolerance_meters=5):
    """Keep bends within a few meters while reducing HTML payload size."""
    if len(points) < 3:
        return points
    latitude = sum(point[0] for point in points) / len(points)
    scale_x = 111_200 * math.cos(math.radians(latitude))
    projected = [(point[1] * scale_x, point[0] * 111_200) for point in points]
    keep = {0, len(points) - 1}
    stack = [(0, len(points) - 1)]
    while stack:
        first, last = stack.pop()
        ax, ay = projected[first]
        bx, by = projected[last]
        dx, dy = bx - ax, by - ay
        denominator = dx * dx + dy * dy
        farthest, farthest_index = -1.0, None
        for index in range(first + 1, last):
            px, py = projected[index]
            fraction = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / denominator)) if denominator else 0
            distance = math.hypot(px - ax - fraction * dx, py - ay - fraction * dy)
            if distance > farthest:
                farthest, farthest_index = distance, index
        if farthest > tolerance_meters:
            keep.add(farthest_index)
            stack.extend(((first, farthest_index), (farthest_index, last)))
    return [points[index] for index in sorted(keep)]


def build(source):
    ways = source["elements"]
    roads = {}
    for name, key in ROAD_KEYS.items():
        matching = [way for way in ways if way.get("tags", {}).get("name") == name
                    and way.get("nodes") and way.get("geometry")]
        paths = stitch_ways(matching)
        if paths:
            roads[key] = [
                [[round(latitude, 6), round(longitude, 6)] for latitude, longitude in simplify(path)]
                for path in paths
            ]
    return {"source": "OpenStreetMap contributors (ODbL)",
            "osm_timestamp": source.get("osm3s", {}).get("timestamp_osm_base"),
            "forest": roads}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=Path("freezing_road_geometry.json"))
    args = parser.parse_args()
    result = build(json.loads(args.input.read_text(encoding="utf-8")))
    args.output.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {sum(len(line) for lines in result['forest'].values() for line in lines)} road vertices")


if __name__ == "__main__":
    main()
