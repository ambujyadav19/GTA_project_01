from flask import Flask, render_template, jsonify, request
import numpy as np
import random

app = Flask(__name__)

# ============================================================
#                    BIDDER STRATEGIES
# ============================================================

def strategy_truthful(valuation, n_bidders, auction_type):
    """Bid exactly the true valuation."""
    return valuation

def strategy_shaded(valuation, n_bidders, auction_type):
    """Bid a fraction of valuation — optimal for FPSB."""
    if auction_type == 'first_price':
        shade_factor = (n_bidders - 1) / n_bidders  # BNE optimal
        return valuation * shade_factor
    return valuation  # No shading needed in second-price

def strategy_random(valuation, n_bidders, auction_type):
    """Bid randomly between 50% and 100% of valuation."""
    return valuation * random.uniform(0.5, 1.0)

def strategy_aggressive(valuation, n_bidders, auction_type):
    """Bid 95% of valuation — aggressive strategy."""
    return valuation * 0.95

def strategy_conservative(valuation, n_bidders, auction_type):
    """Bid 60% of valuation — very conservative."""
    return valuation * 0.60

def strategy_risk_averse(valuation, n_bidders, auction_type):
    """Risk-averse CRRA bidding (α = 0.5)."""
    alpha = 0.5
    if auction_type == 'first_price':
        shade = (n_bidders - 1) / (n_bidders - 1 + alpha)
        return valuation * shade
    return valuation

STRATEGIES = {
    'truthful': {'fn': strategy_truthful, 'color': '#3b82f6', 'label': 'Truthful'},
    'shaded': {'fn': strategy_shaded, 'color': '#f59e0b', 'label': 'BNE Optimal (Shaded)'},
    'random': {'fn': strategy_random, 'color': '#ef4444', 'label': 'Random'},
    'aggressive': {'fn': strategy_aggressive, 'color': '#8b5cf6', 'label': 'Aggressive'},
    'conservative': {'fn': strategy_conservative, 'color': '#10b981', 'label': 'Conservative'},
    'risk_averse': {'fn': strategy_risk_averse, 'color': '#ec4899', 'label': 'Risk Averse'},
}

# ============================================================
#                    AUCTION ENGINES
# ============================================================

def run_english_auction(bidders):
    """
    English Auction: Ascending price auction.
    Bidders drop out when price exceeds valuation.
    Winner pays just above second-highest valuation.
    """
    # Sort by valuation descending
    sorted_bidders = sorted(bidders, key=lambda b: b['valuation'], reverse=True)
    winner = sorted_bidders[0]
    second_highest_val = sorted_bidders[1]['valuation']
    
    # Price = second highest valuation + small increment
    price = second_highest_val + 0.01
    
    results = []
    for b in bidders:
        is_winner = (b['id'] == winner['id'])
        results.append({
            'id': b['id'],
            'strategy': b['strategy'],
            'valuation': round(b['valuation'], 2),
            'bid': round(b['valuation'], 2),  # Everyone bids up to valuation
            'is_winner': is_winner,
            'price_paid': round(price, 2) if is_winner else 0,
            'profit': round(b['valuation'] - price, 2) if is_winner else 0,
        })
    
    return results, round(price, 2)


def run_first_price_auction(bidders, n_bidders):
    """
    First-Price Sealed-Bid Auction.
    Highest bidder wins and pays their own bid.
    """
    # Compute bids using each bidder's strategy
    for b in bidders:
        strategy_fn = STRATEGIES[b['strategy']]['fn']
        b['bid'] = strategy_fn(b['valuation'], n_bidders, 'first_price')
    
    # Winner = highest bid
    winner = max(bidders, key=lambda b: b['bid'])
    
    results = []
    for b in bidders:
        is_winner = (b['id'] == winner['id'])
        results.append({
            'id': b['id'],
            'strategy': b['strategy'],
            'valuation': round(b['valuation'], 2),
            'bid': round(b['bid'], 2),
            'is_winner': is_winner,
            'price_paid': round(b['bid'], 2) if is_winner else 0,
            'profit': round(b['valuation'] - b['bid'], 2) if is_winner else 0,
        })
    
    return results, round(winner['bid'], 2)


def run_second_price_auction(bidders, n_bidders):
    """
    Second-Price Sealed-Bid (Vickrey) Auction.
    Highest bidder wins but pays the second-highest bid.
    """
    for b in bidders:
        strategy_fn = STRATEGIES[b['strategy']]['fn']
        b['bid'] = strategy_fn(b['valuation'], n_bidders, 'second_price')
    
    sorted_by_bid = sorted(bidders, key=lambda b: b['bid'], reverse=True)
    winner = sorted_by_bid[0]
    second_price = sorted_by_bid[1]['bid']
    
    results = []
    for b in bidders:
        is_winner = (b['id'] == winner['id'])
        results.append({
            'id': b['id'],
            'strategy': b['strategy'],
            'valuation': round(b['valuation'], 2),
            'bid': round(b['bid'], 2),
            'is_winner': is_winner,
            'price_paid': round(second_price, 2) if is_winner else 0,
            'profit': round(b['valuation'] - second_price, 2) if is_winner else 0,
        })
    
    return results, round(second_price, 2)


# ============================================================
#                    SIMULATION ENGINE
# ============================================================

def run_simulation(auction_type, strategies, n_bidders, n_rounds, val_min, val_max):
    """Run multiple rounds of auctions and collect statistics."""
    
    stats = {s: {
        'wins': 0,
        'total_profit': 0,
        'profits': [],
        'bids': [],
        'valuations': [],
        'rounds_data': [],
    } for s in strategies}
    
    revenue_per_round = []
    efficiency_count = 0
    all_rounds = []
    
    for round_num in range(n_rounds):
        # Create bidders with random valuations
        bidders = []
        for i in range(n_bidders):
            strategy = strategies[i % len(strategies)]
            valuation = random.uniform(val_min, val_max)
            bidders.append({
                'id': i,
                'strategy': strategy,
                'valuation': valuation,
                'bid': 0,
            })
        
        # Run the auction
        if auction_type == 'english':
            results, revenue = run_english_auction(bidders)
        elif auction_type == 'first_price':
            results, revenue = run_first_price_auction(bidders, n_bidders)
        elif auction_type == 'second_price':
            results, revenue = run_second_price_auction(bidders, n_bidders)
        else:
            return {'error': 'Unknown auction type'}
        
        revenue_per_round.append(revenue)
        
        # Check efficiency
        highest_val_bidder = max(results, key=lambda r: r['valuation'])
        winner = [r for r in results if r['is_winner']][0]
        if winner['id'] == highest_val_bidder['id']:
            efficiency_count += 1
        
        # Collect stats per strategy
        for r in results:
            s = r['strategy']
            if r['is_winner']:
                stats[s]['wins'] += 1
            stats[s]['total_profit'] += r['profit'] if r['is_winner'] else 0
            stats[s]['profits'].append(r['profit'] if r['is_winner'] else 0)
            stats[s]['bids'].append(r['bid'])
            stats[s]['valuations'].append(r['valuation'])
        
        # Save first 10 rounds for detail view
        if round_num < 10:
            all_rounds.append(results)
    
    # Compile summary
    summary = {}
    for s in strategies:
        n_appearances = stats[s]['profits'].__len__()
        summary[s] = {
            'label': STRATEGIES[s]['label'],
            'color': STRATEGIES[s]['color'],
            'wins': stats[s]['wins'],
            'win_rate': round(stats[s]['wins'] / n_appearances * 100, 1) if n_appearances > 0 else 0,
            'avg_profit': round(stats[s]['total_profit'] / max(stats[s]['wins'], 1), 2),
            'total_profit': round(stats[s]['total_profit'], 2),
            'avg_bid': round(np.mean(stats[s]['bids']), 2),
            'avg_valuation': round(np.mean(stats[s]['valuations']), 2),
        }
    
    return {
        'summary': summary,
        'revenue': {
            'average': round(np.mean(revenue_per_round), 2),
            'std': round(np.std(revenue_per_round), 2),
            'per_round': [round(r, 2) for r in revenue_per_round[:50]],  # First 50 rounds
        },
        'efficiency': round(efficiency_count / n_rounds * 100, 1),
        'sample_rounds': all_rounds,
        'n_rounds': n_rounds,
        'n_bidders': n_bidders,
        'auction_type': auction_type,
    }


# ============================================================
#                    THEORY CALCULATOR
# ============================================================

def get_theory(auction_type, n_bidders, val_min, val_max):
    """Calculate theoretical predictions."""
    # For Uniform distribution
    n = n_bidders
    val_range = val_max - val_min
    
    # Expected revenue (Uniform distribution)
    expected_revenue = val_min + val_range * (n - 1) / (n + 1)
    
    # Optimal bid shading (FPSB)
    shade_factor = (n - 1) / n
    
    # Expected winner valuation
    expected_winner_val = val_min + val_range * n / (n + 1)
    
    # Expected winner profit
    expected_winner_profit = val_range / (n * (n + 1))
    
    return {
        'expected_revenue': round(expected_revenue, 2),
        'shade_factor': round(shade_factor, 4),
        'expected_winner_valuation': round(expected_winner_val, 2),
        'expected_winner_profit': round(expected_winner_profit, 2),
        'revenue_equivalence': auction_type in ['first_price', 'second_price', 'english'],
    }


# ============================================================
#                        ROUTES
# ============================================================

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/strategies', methods=['GET'])
def get_strategies():
    """Return available strategies."""
    return jsonify({k: {'label': v['label'], 'color': v['color']} for k, v in STRATEGIES.items()})


@app.route('/api/simulate', methods=['POST'])
def simulate():
    """Run a simulation with given parameters."""
    data = request.json
    
    auction_type = data.get('auction_type', 'first_price')
    strategies = data.get('strategies', ['truthful', 'shaded'])
    n_bidders = data.get('n_bidders', 4)
    n_rounds = data.get('n_rounds', 500)
    val_min = data.get('val_min', 0)
    val_max = data.get('val_max', 100)
    
    results = run_simulation(auction_type, strategies, n_bidders, n_rounds, val_min, val_max)
    theory = get_theory(auction_type, n_bidders, val_min, val_max)
    results['theory'] = theory
    
    return jsonify(results)


@app.route('/api/compare', methods=['POST'])
def compare_auctions():
    """Compare all three auction types with same strategies."""
    data = request.json
    strategies = data.get('strategies', ['truthful', 'shaded'])
    n_bidders = data.get('n_bidders', 4)
    n_rounds = data.get('n_rounds', 500)
    val_min = data.get('val_min', 0)
    val_max = data.get('val_max', 100)
    
    comparison = {}
    for atype in ['english', 'first_price', 'second_price']:
        result = run_simulation(atype, strategies, n_bidders, n_rounds, val_min, val_max)
        theory = get_theory(atype, n_bidders, val_min, val_max)
        result['theory'] = theory
        comparison[atype] = result
    
    return jsonify(comparison)


if __name__ == '__main__':
    app.run(debug=True, port=5000)