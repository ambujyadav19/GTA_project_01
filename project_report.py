from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

# Create presentation
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

# Define color scheme (from the project)
colors = {
    'dark_bg': RGBColor(15, 23, 42),
    'blue': RGBColor(59, 130, 246),
    'orange': RGBColor(245, 158, 11),
    'red': RGBColor(239, 68, 68),
    'purple': RGBColor(139, 92, 246),
    'green': RGBColor(16, 185, 129),
    'pink': RGBColor(236, 72, 153),
    'white': RGBColor(241, 245, 249),
}

def add_title_slide(title, subtitle):
    """Add title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = colors['dark_bg']
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1.5))
    title_frame = title_box.text_frame
    title_frame.word_wrap = True
    p = title_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(54)
    p.font.bold = True
    p.font.color.rgb = colors['blue']
    p.alignment = PP_ALIGN.CENTER
    
    # Subtitle
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.2), Inches(9), Inches(2))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.word_wrap = True
    p = subtitle_frame.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(24)
    p.font.color.rgb = colors['white']
    p.alignment = PP_ALIGN.CENTER

def add_content_slide(title, content_points, accent_color=colors['blue']):
    """Add content slide with bullet points"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = colors['dark_bg']
    
    # Title bar
    title_shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(1))
    title_shape.fill.solid()
    title_shape.fill.fore_color.rgb = accent_color
    title_shape.line.color.rgb = accent_color
    
    title_frame = title_shape.text_frame
    p = title_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = RGBColor(241, 245, 249)
    p.space_before = Pt(12)
    
    # Content
    left = Inches(0.7)
    top = Inches(1.5)
    width = Inches(8.6)
    height = Inches(5.5)
    
    text_box = slide.shapes.add_textbox(left, top, width, height)
    text_frame = text_box.text_frame
    text_frame.word_wrap = True
    
    for i, point in enumerate(content_points):
        if i > 0:
            text_frame.add_paragraph()
        p = text_frame.paragraphs[i]
        p.text = point
        p.font.size = Pt(18)
        p.font.color.rgb = colors['white']
        p.space_after = Pt(12)
        p.level = 0

# Slide 1: Title
add_title_slide("🎯 AUCTION SIMULATOR", "Game Theoretic Analysis of Bidding Strategies")

# Slide 2: Project Overview
add_content_slide("Project Overview", [
    "• Interactive web-based application for simulating auctions",
    "• Analyzes and compares different bidding strategies",
    "• Supports multiple auction types used in real-world economics",
    "• Built with Flask backend and interactive JavaScript frontend",
    "• Educational tool for Game Theory and Auction Theory",
], colors['blue'])

# Slide 3: Auction Types
add_content_slide("Supported Auction Types", [
    "🔒 First-Price Sealed-Bid (FPSB)",
    "   - Highest bidder wins and pays their own bid",
    "",
    "🏆 Second-Price Sealed-Bid (Vickrey)",
    "   - Highest bidder wins but pays second-highest bid",
    "",
    "📈 English Auction (Ascending Price)",
    "   - Price rises; bidders drop out until one remains",
], colors['orange'])

# Slide 4: Bidding Strategies
add_content_slide("Bidding Strategies Analyzed", [
    "✓ Truthful: Bid exactly true valuation",
    "✓ BNE Optimal (Shaded): Optimal first-price bidding",
    "✓ Aggressive: Bid 95% of valuation",
    "✓ Conservative: Bid 60% of valuation",
    "✓ Random: Bid 50%-100% of valuation randomly",
    "✓ Risk Averse: CRRA-based bidding (α=0.5)",
], colors['purple'])

# Slide 5: Key Features
add_content_slide("Key Features", [
    "📊 Comprehensive Simulation Engine",
    "   Runs 100-5000 auction rounds with statistical analysis",
    "",
    "📈 Performance Metrics",
    "   Win rates, profit analysis, bid/valuation comparison",
    "",
    "🎮 Interactive Controls",
    "   Adjust: # bidders (2-10), rounds, max valuation, strategies",
], colors['green'])

# Slide 6: Technical Architecture
add_content_slide("Technical Stack", [
    "Backend:",
    "   • Flask 3.0.0 - Web framework",
    "   • NumPy 1.26.2 - Statistical calculations",
    "   • Python 3 - Core logic",
    "",
    "Frontend:",
    "   • HTML5, CSS3 (Dark theme design)",
    "   • Chart.js - Data visualization",
    "   • JavaScript - Interactive controls",
], colors['pink'])

# Slide 7: File Structure
add_content_slide("Project Structure", [
    "app.py",
    "   Core Flask application with auction engines",
    "",
    "templates/index.html",
    "   Interactive web interface",
    "",
    "static/css/style.css",
    "   Responsive dark theme styling",
    "",
    "static/js/main.js",
    "   Simulation control & visualization logic",
], colors['red'])

# Slide 8: Core Algorithms - Part 1
add_content_slide("Auction Engine: English Auction", [
    "Algorithm Flow:",
    "  1. Sort bidders by valuation (descending)",
    "  2. Highest valuation bidder wins",
    "  3. Winner pays second-highest valuation + small increment",
    "",
    "Property: Efficient (highest-value bidder always wins)",
    "",
    "Characteristic: Incentive-compatible - bidders bid up to valuation",
], colors['blue'])

# Slide 9: Core Algorithms - Part 2
add_content_slide("Auction Engine: First-Price Sealed-Bid", [
    "Algorithm Flow:",
    "  1. Each bidder applies their strategy to valuation",
    "  2. Bidder with highest bid wins",
    "  3. Winner pays their own bid amount",
    "",
    "Key Insight: Optimal bid < valuation (bid shading)",
    "   - Shade factor = (n-1)/n under Bayesian Nash Equilibrium",
    "",
    "Property: May be inefficient",
], colors['orange'])

# Slide 10: Core Algorithms - Part 3
add_content_slide("Auction Engine: Second-Price (Vickrey)", [
    "Algorithm Flow:",
    "  1. Each bidder submits sealed bid",
    "  2. Highest bid wins",
    "  3. Winner pays second-highest bid",
    "",
    "Key Property: Truth-telling is dominant strategy!",
    "",
    "Incentive Compatibility:",
    "   Truthful bidding optimal regardless of others' strategies",
], colors['purple'])

# Slide 11: Statistical Analysis
add_content_slide("Simulation Analysis Metrics", [
    "Per-Strategy Statistics:",
    "  • Win rate (percentage of auctions won)",
    "  • Total and average profit",
    "  • Average bid and valuation",
    "",
    "Market-Level Metrics:",
    "  • Average revenue and std. deviation",
    "  • Allocative efficiency (correct winner rate)",
    "  • Sample data from first 10 rounds",
], colors['green'])

# Slide 12: Data Flow
add_content_slide("Simulation Data Flow", [
    "1. User Input: Auction type, strategies, parameters",
    "",
    "2. Generate Bidders: Random valuations (uniform distribution)",
    "",
    "3. Run Auctions: Apply strategy-specific bid calculations",
    "",
    "4. Collect Results: Per-round outcomes and statistics",
    "",
    "5. Aggregate Stats: Win rates, profits, efficiencies",
    "",
    "6. Return Analysis: Summary data & sample rounds to frontend",
], colors['pink'])

# Slide 13: Game Theory Foundations
add_content_slide("Game Theory Foundations", [
    "🎓 Bayesian Nash Equilibrium (BNE)",
    "   Optimal bidding strategies in incomplete information",
    "",
    "🎓 Dominant Strategy Equilibrium",
    "   Truth-telling in second-price auctions",
    "",
    "🎓 Allocative Efficiency",
    "   Item awarded to bidder with highest valuation",
    "",
    "🎓 Revenue Equivalence",
    "   Expected revenue comparison across auction types",
], colors['red'])

# Slide 14: Use Cases
add_content_slide("Educational & Practical Applications", [
    "📚 Teaching: Game theory, auction theory, mechanism design",
    "",
    "🔬 Research: Compare bidding strategy performance",
    "",
    "💼 Analysis: Understand auction design trade-offs",
    "",
    "🎯 Exploration: Test custom bidding strategies",
    "",
    "📊 Visualization: See strategy performance in real-time",
], colors['blue'])

# Slide 15: Strengths
add_content_slide("Project Strengths", [
    "✅ Well-designed architecture separating concerns",
    "",
    "✅ Comprehensive strategy implementation",
    "",
    "✅ Accurate economic/game theory modeling",
    "",
    "✅ Responsive, intuitive user interface",
    "",
    "✅ Extensible: Easy to add new strategies/auction types",
    "",
    "✅ Statistical rigor with proper data collection",
], colors['green'])

# Slide 16: Potential Enhancements
add_content_slide("Potential Enhancements", [
    "🔧 Export simulation results (CSV/JSON)",
    "",
    "🔧 Custom bidder valuation distributions",
    "",
    "🔧 Real-time animated auction visualization",
    "",
    "🔧 Multi-item auction simulations",
    "",
    "🔧 Network effects or coalition strategies",
    "",
    "🔧 Persistent data storage for comparison studies",
], colors['orange'])

# Slide 17: Deployment & Scalability
add_content_slide("Deployment Considerations", [
    "Current Setup: Flask development server",
    "",
    "Production Deployment:",
    "  • Use Gunicorn/Waitress WSGI server",
    "  • Deploy via Docker container",
    "  • Load balancing for concurrent users",
    "",
    "Scalability:",
    "  • Large simulations (10k+ rounds) compute on-demand",
    "  • Consider caching for common parameter sets",
], colors['purple'])

# Slide 18: Code Quality Assessment
add_content_slide("Code Quality Assessment", [
    "✓ Clean Architecture: Separation of concerns",
    "",
    "✓ Well-Documented: Clear function descriptions",
    "",
    "✓ Modular Design: Strategies and auction engines isolated",
    "",
    "Recommendations:",
    "  • Add unit tests for auction engines",
    "  • Implement error handling for edge cases",
    "  • Add logging for debugging",
], colors['pink'])

# Slide 19: Conclusion
add_content_slide("Key Takeaways", [
    "🎯 Innovative tool for auction theory education & analysis",
    "",
    "🎯 Demonstrates importance of strategy in sealed-bid auctions",
    "",
    "🎯 Shows truth-telling advantage in second-price auctions",
    "",
    "🎯 Well-architected, extensible codebase",
    "",
    "🎯 Potential for research and educational impact",
], colors['blue'])

# Slide 20: Thank You
slide = prs.slides.add_slide(prs.slide_layouts[6])
background = slide.background
fill = background.fill
fill.solid()
fill.fore_color.rgb = colors['dark_bg']

title_box = slide.shapes.add_textbox(Inches(1), Inches(3), Inches(8), Inches(1.5))
title_frame = title_box.text_frame
p = title_frame.paragraphs[0]
p.text = "Thank You"
p.font.size = Pt(60)
p.font.bold = True
p.font.color.rgb = colors['blue']
p.alignment = PP_ALIGN.CENTER

subtitle_box = slide.shapes.add_textbox(Inches(1), Inches(4.8), Inches(8), Inches(1.5))
subtitle_frame = subtitle_box.text_frame
p = subtitle_frame.paragraphs[0]
p.text = "Auction Simulator: Game Theory Analysis Tool"
p.font.size = Pt(20)
p.font.color.rgb = colors['white']
p.alignment = PP_ALIGN.CENTER

# Save presentation
prs.save(r'c:\Users\Ambuj Yadav\OneDrive\Desktop\rough work\Game_thoery\GTA_Project\PROJECT_REPORT.pptx')
print("✅ PowerPoint Report Created Successfully!")