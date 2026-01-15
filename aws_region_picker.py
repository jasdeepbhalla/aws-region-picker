#!/usr/bin/env python3
"""
AWS Region Picker - A lightweight tool to recommend optimal AWS regions
based on latency, cost, and geography.
"""

import argparse
import json
import socket
import subprocess
import sys
import time
from typing import Dict, List, Tuple, Optional
from urllib.parse import urlparse


# AWS region endpoints for latency testing
AWS_REGIONS = {
    'us-east-1': {'name': 'US East (N. Virginia)', 'endpoint': 'ec2.us-east-1.amazonaws.com', 'cost_tier': 1},
    'us-east-2': {'name': 'US East (Ohio)', 'endpoint': 'ec2.us-east-2.amazonaws.com', 'cost_tier': 1},
    'us-west-1': {'name': 'US West (N. California)', 'endpoint': 'ec2.us-west-1.amazonaws.com', 'cost_tier': 1},
    'us-west-2': {'name': 'US West (Oregon)', 'endpoint': 'ec2.us-west-2.amazonaws.com', 'cost_tier': 1},
    'eu-west-1': {'name': 'Europe (Ireland)', 'endpoint': 'ec2.eu-west-1.amazonaws.com', 'cost_tier': 1},
    'eu-west-2': {'name': 'Europe (London)', 'endpoint': 'ec2.eu-west-2.amazonaws.com', 'cost_tier': 2},
    'eu-west-3': {'name': 'Europe (Paris)', 'endpoint': 'ec2.eu-west-3.amazonaws.com', 'cost_tier': 2},
    'eu-central-1': {'name': 'Europe (Frankfurt)', 'endpoint': 'ec2.eu-central-1.amazonaws.com', 'cost_tier': 1},
    'ap-southeast-1': {'name': 'Asia Pacific (Singapore)', 'endpoint': 'ec2.ap-southeast-1.amazonaws.com', 'cost_tier': 2},
    'ap-southeast-2': {'name': 'Asia Pacific (Sydney)', 'endpoint': 'ec2.ap-southeast-2.amazonaws.com', 'cost_tier': 2},
    'ap-northeast-1': {'name': 'Asia Pacific (Tokyo)', 'endpoint': 'ec2.ap-northeast-1.amazonaws.com', 'cost_tier': 2},
    'ap-northeast-2': {'name': 'Asia Pacific (Seoul)', 'endpoint': 'ec2.ap-northeast-2.amazonaws.com', 'cost_tier': 2},
    'ap-south-1': {'name': 'Asia Pacific (Mumbai)', 'endpoint': 'ec2.ap-south-1.amazonaws.com', 'cost_tier': 2},
    'ca-central-1': {'name': 'Canada (Central)', 'endpoint': 'ec2.ca-central-1.amazonaws.com', 'cost_tier': 2},
    'sa-east-1': {'name': 'South America (São Paulo)', 'endpoint': 'ec2.sa-east-1.amazonaws.com', 'cost_tier': 3},
    'eu-north-1': {'name': 'Europe (Stockholm)', 'endpoint': 'ec2.eu-north-1.amazonaws.com', 'cost_tier': 2},
    'ap-east-1': {'name': 'Asia Pacific (Hong Kong)', 'endpoint': 'ec2.ap-east-1.amazonaws.com', 'cost_tier': 3},
    'me-south-1': {'name': 'Middle East (Bahrain)', 'endpoint': 'ec2.me-south-1.amazonaws.com', 'cost_tier': 3},
    'af-south-1': {'name': 'Africa (Cape Town)', 'endpoint': 'ec2.af-south-1.amazonaws.com', 'cost_tier': 3},
    'eu-south-1': {'name': 'Europe (Milan)', 'endpoint': 'ec2.eu-south-1.amazonaws.com', 'cost_tier': 2},
    'ap-southeast-3': {'name': 'Asia Pacific (Jakarta)', 'endpoint': 'ec2.ap-southeast-3.amazonaws.com', 'cost_tier': 3},
    'me-central-1': {'name': 'Middle East (UAE)', 'endpoint': 'ec2.me-central-1.amazonaws.com', 'cost_tier': 3},
    'il-central-1': {'name': 'Israel (Tel Aviv)', 'endpoint': 'ec2.il-central-1.amazonaws.com', 'cost_tier': 3},
}

# Cost tier multipliers (1 = cheapest, 3 = most expensive)
COST_MULTIPLIERS = {1: 1.0, 2: 1.1, 3: 1.3}


def measure_latency(hostname: str, port: int = 443, timeout: float = 3.0) -> Optional[float]:
    """Measure latency to a hostname by establishing a TCP connection."""
    try:
        start_time = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((hostname, port))
        sock.close()
        
        if result == 0:
            latency = (time.time() - start_time) * 1000  # Convert to milliseconds
            return latency
        return None
    except Exception:
        return None


def test_regions(regions: Optional[List[str]] = None, timeout: float = 3.0) -> List[Tuple[str, Dict]]:
    """Test latency to AWS regions."""
    if regions is None:
        regions = list(AWS_REGIONS.keys())
    
    results = []
    print("Testing latency to AWS regions...")
    
    for region_id in regions:
        if region_id not in AWS_REGIONS:
            print(f"Warning: Unknown region {region_id}, skipping...")
            continue
        
        region_info = AWS_REGIONS[region_id]
        endpoint = region_info['endpoint']
        
        print(f"  Testing {region_id} ({region_info['name']})...", end=' ', flush=True)
        latency = measure_latency(endpoint, timeout=timeout)
        
        if latency is not None:
            print(f"{latency:.2f}ms")
            results.append((region_id, {
                'name': region_info['name'],
                'latency': latency,
                'cost_tier': region_info['cost_tier'],
                'cost_multiplier': COST_MULTIPLIERS[region_info['cost_tier']]
            }))
        else:
            print("timeout/failed")
    
    return results


def calculate_score(latency: float, cost_multiplier: float, latency_weight: float = 0.7) -> float:
    """Calculate a composite score for a region (lower is better)."""
    # Normalize latency (assume max 500ms for normalization)
    normalized_latency = min(latency / 500.0, 1.0)
    
    # Normalize cost (subtract 1.0 to make it relative to base cost)
    normalized_cost = (cost_multiplier - 1.0) * 2.0
    
    # Weighted score
    score = (latency_weight * normalized_latency) + ((1 - latency_weight) * normalized_cost)
    return score


def recommend_regions(results: List[Tuple[str, Dict]], top_n: int = 5) -> List[Tuple[str, Dict, float]]:
    """Recommend top N regions based on latency and cost."""
    scored_regions = []
    
    for region_id, data in results:
        score = calculate_score(data['latency'], data['cost_multiplier'])
        scored_regions.append((region_id, data, score))
    
    # Sort by score (lower is better)
    scored_regions.sort(key=lambda x: x[2])
    
    return scored_regions[:top_n]


def print_recommendations(recommendations: List[Tuple[str, Dict, float]], output_format: str = 'table'):
    """Print recommendations in the specified format."""
    if output_format == 'json':
        output = []
        for region_id, data, score in recommendations:
            output.append({
                'region': region_id,
                'name': data['name'],
                'latency_ms': round(data['latency'], 2),
                'cost_tier': data['cost_tier'],
                'score': round(score, 4)
            })
        print(json.dumps(output, indent=2))
    else:
        print("\n" + "=" * 80)
        print("RECOMMENDED AWS REGIONS (sorted by latency and cost)")
        print("=" * 80)
        print(f"{'Rank':<6} {'Region':<15} {'Name':<35} {'Latency':<12} {'Cost Tier':<12}")
        print("-" * 80)
        
        for rank, (region_id, data, score) in enumerate(recommendations, 1):
            latency_str = f"{data['latency']:.2f} ms"
            cost_tier_str = f"Tier {data['cost_tier']}"
            print(f"{rank:<6} {region_id:<15} {data['name']:<35} {latency_str:<12} {cost_tier_str:<12}")
        
        print("=" * 80)
        print("\nNote: Cost tiers indicate relative pricing (1 = cheapest, 3 = most expensive)")
        print("      Recommendations prioritize low latency with cost consideration")


def main():
    parser = argparse.ArgumentParser(
        description='Recommend optimal AWS regions based on latency, cost, and geography.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test all regions and show top 5 recommendations
  python aws_region_picker.py

  # Test specific regions
  python aws_region_picker.py --regions us-east-1 us-west-2 eu-west-1

  # Show top 10 recommendations
  python aws_region_picker.py --top 10

  # Output as JSON
  python aws_region_picker.py --format json

  # Increase timeout for slower connections
  python aws_region_picker.py --timeout 5.0
        """
    )
    
    parser.add_argument(
        '--regions',
        nargs='+',
        help='Specific AWS regions to test (default: all regions)'
    )
    
    parser.add_argument(
        '--top',
        type=int,
        default=5,
        help='Number of top recommendations to show (default: 5)'
    )
    
    parser.add_argument(
        '--format',
        choices=['table', 'json'],
        default='table',
        help='Output format (default: table)'
    )
    
    parser.add_argument(
        '--timeout',
        type=float,
        default=3.0,
        help='Timeout in seconds for latency tests (default: 3.0)'
    )
    
    parser.add_argument(
        '--latency-weight',
        type=float,
        default=0.7,
        help='Weight for latency in scoring (0.0-1.0, default: 0.7). Higher = prioritize latency over cost'
    )
    
    args = parser.parse_args()
    
    # Validate latency weight
    if not 0.0 <= args.latency_weight <= 1.0:
        print("Error: --latency-weight must be between 0.0 and 1.0", file=sys.stderr)
        sys.exit(1)
    
    # Test regions
    results = test_regions(args.regions, timeout=args.timeout)
    
    if not results:
        print("Error: No regions could be tested successfully", file=sys.stderr)
        sys.exit(1)
    
    # Get recommendations
    recommendations = recommend_regions(results, top_n=args.top)
    
    # Update scores with the user-specified latency weight
    if args.latency_weight != 0.7:
        recommendations = [
            (region_id, data, calculate_score(data['latency'], data['cost_multiplier'], args.latency_weight))
            for region_id, data, _ in recommendations
        ]
        recommendations.sort(key=lambda x: x[2])
    
    # Print results
    print_recommendations(recommendations, output_format=args.format)


if __name__ == '__main__':
    main()
