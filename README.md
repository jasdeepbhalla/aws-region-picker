# aws-region-picker

A lightweight Python tool and CLI that recommends optimal AWS regions based on latency, cost, and geography.

## Features

- **Latency Testing**: Measures actual network latency to AWS region endpoints
- **Cost Awareness**: Considers regional pricing differences (tier-based)
- **Geographic Optimization**: Helps you find the closest regions to your location
- **Flexible Output**: Supports both human-readable table and JSON output formats
- **Zero Dependencies**: Uses only Python standard library - no external packages required

## Requirements

- Python 3.6 or higher
- Internet connection for latency testing

## Installation

### Option 1: Direct Usage (No Installation)

Simply download the script and run it directly:

```bash
python aws_region_picker.py
```

### Option 2: Install as Package

Install the package using pip:

```bash
pip install -e .
```

After installation, you can run it from anywhere:

```bash
aws-region-picker
```

## Usage

### Basic Usage

Test all AWS regions and get top 5 recommendations:

```bash
python aws_region_picker.py
```

### Test Specific Regions

Test only specific regions:

```bash
python aws_region_picker.py --regions us-east-1 us-west-2 eu-west-1
```

### Get More Recommendations

Show top 10 regions instead of default 5:

```bash
python aws_region_picker.py --top 10
```

### JSON Output

Get results in JSON format for scripting:

```bash
python aws_region_picker.py --format json
```

### Adjust Timeout

For slower connections, increase the timeout:

```bash
python aws_region_picker.py --timeout 5.0
```

### Prioritize Latency vs Cost

Adjust the weighting between latency and cost (0.0 = all cost, 1.0 = all latency):

```bash
# Prioritize cost over latency
python aws_region_picker.py --latency-weight 0.5

# Prioritize latency over cost
python aws_region_picker.py --latency-weight 0.9
```

## Command Line Options

```
  --regions REGIONS [REGIONS ...]
                        Specific AWS regions to test (default: all regions)
  
  --top N               Number of top recommendations to show (default: 5)
  
  --format {table,json}
                        Output format (default: table)
  
  --timeout SECONDS     Timeout in seconds for latency tests (default: 3.0)
  
  --latency-weight FLOAT
                        Weight for latency in scoring (0.0-1.0, default: 0.7)
                        Higher = prioritize latency over cost
```

## How It Works

The tool uses a multi-factor approach to recommend the best AWS regions for your use case. Here's a detailed breakdown:

### 1. Latency Measurement

The tool measures actual network latency by establishing TCP connections to AWS EC2 service endpoints in each region:

- **Method**: Creates a TCP socket connection to each region's EC2 endpoint (port 443)
- **Measurement**: Records the time taken to establish the connection (round-trip time)
- **Accuracy**: This provides a realistic estimate of network latency from your location to each AWS region
- **Timeout Handling**: Regions that don't respond within the timeout period are excluded from recommendations

The latency measurement reflects the actual network path from your current location to each AWS region, which is crucial for applications sensitive to network delay.

### 2. Cost Tier Classification

AWS regions have different pricing structures. The tool categorizes regions into cost tiers:

- **Tier 1** (Multiplier: 1.0x): Regions with the lowest base pricing (e.g., us-east-1, us-west-2, eu-west-1)
- **Tier 2** (Multiplier: 1.1x): Regions with moderate pricing (e.g., eu-west-2, ap-southeast-1)
- **Tier 3** (Multiplier: 1.3x): Regions with higher pricing (e.g., sa-east-1, ap-east-1, me-south-1)

These tiers are based on general AWS pricing patterns where older, more established regions typically offer lower costs, while newer or specialized regions may have premium pricing.

### 3. Composite Scoring Algorithm

The tool calculates a composite score for each region using a weighted formula:

```
Score = (latency_weight × normalized_latency) + ((1 - latency_weight) × normalized_cost)
```

Where:
- **normalized_latency**: Latency normalized to a 0-1 scale (assuming max 500ms)
- **normalized_cost**: Cost multiplier normalized relative to base cost
- **latency_weight**: User-configurable weight (default: 0.7, meaning 70% latency, 30% cost)

**Lower scores are better** - regions are ranked from lowest (best) to highest (worst) score.

### 4. Ranking and Recommendations

After calculating scores for all tested regions:

1. Regions are sorted by their composite score (ascending)
2. The top N regions (default: 5) are selected as recommendations
3. Results are displayed with detailed metrics including latency, cost tier, and rank

### Why This Approach Works

- **Real-world Testing**: Actual latency measurements provide more accurate results than geographic distance alone
- **Balanced Recommendations**: The weighted scoring ensures you get regions that balance both performance and cost
- **Flexible**: You can adjust the latency/cost weighting based on your priorities
- **Transparent**: All measurements and calculations are visible in the output

### Example Scenario

If you're located on the US West Coast:
- **us-west-2** might have the lowest latency (~50ms) and Tier 1 pricing → Best overall score
- **us-east-1** might have slightly higher latency (~80ms) but same Tier 1 pricing → Good alternative
- **eu-west-1** might have much higher latency (~150ms) but Tier 1 pricing → Lower rank
- **ap-east-1** might have high latency (~200ms) and Tier 3 pricing → Lowest rank

The tool automatically identifies these patterns and presents the optimal regions for your specific location and requirements.

## Example Output

```
Testing latency to AWS regions...
  Testing us-east-1 (US East (N. Virginia))... 45.23ms
  Testing us-west-2 (US West (Oregon))... 52.18ms
  Testing eu-west-1 (Europe (Ireland))... 98.45ms
  ...

================================================================================
RECOMMENDED AWS REGIONS (sorted by latency and cost)
================================================================================
Rank   Region          Name                                 Latency      Cost Tier   
--------------------------------------------------------------------------------
1      us-east-1       US East (N. Virginia)                45.23 ms     Tier 1      
2      us-west-2       US West (Oregon)                      52.18 ms     Tier 1      
3      us-east-2       US East (Ohio)                        58.92 ms     Tier 1      
4      eu-west-1       Europe (Ireland)                       98.45 ms    Tier 1      
5      eu-central-1    Europe (Frankfurt)                    105.67 ms   Tier 1      
================================================================================

Note: Cost tiers indicate relative pricing (1 = cheapest, 3 = most expensive)
      Recommendations prioritize low latency with cost consideration
```

## Notes

- Latency measurements are approximate and can vary based on network conditions
- Cost tiers are based on general AWS pricing patterns and may not reflect all services
- Some regions may timeout if they're unreachable from your network
- The tool requires outbound HTTPS (port 443) access to AWS endpoints

## License

See LICENSE file for details.
