# Pre-cached sample data for offline testing and quick demonstrations.

SAMPLES = {
    "AAPL": {
        "company_name": "Apple Inc.",
        "years": ("2024", "2025"),
        "2024": """ITEM 1A. RISK FACTORS

We operate in a highly competitive market subject to rapid technological shifts. Our key risk areas include:
- Global Supply Chain: We rely on single-source and limited-source suppliers for several components, including memory chips, camera modules, and custom components. Most of our hardware is assembled in outsourced factories located in Asia. Any disruption due to regional conflicts, natural disasters, or transportation bottlenecks could severely impact our product deliveries.
- Intellectual Property: We face continuous litigation from patent assertion entities (patent trolls) and competitors claiming infringement. Defending these claims is costly and diverts management resources.
- Cybersecurity: We store sensitive customer data, including health, financial, and personal information on iCloud. A major breach could damage our brand reputation and result in severe regulatory fines under laws like GDPR.
- Geopolitical and Trade Risks: Tariffs and trade restrictions between the US and China could increase cost of goods sold and reduce demand for our products in overseas markets.
""",
        "2025": """ITEM 1A. RISK FACTORS

We operate in a highly competitive market subject to rapid technological shifts. Our key risk areas include:
- Global Supply Chain: We rely on single-source and limited-source suppliers for several components, including advanced custom silicon chips. While we continue to diversify, our assembly and packaging remain heavily concentrated in Asia. In the past fiscal year, we experienced active component shortages that delayed shipments of key product lines.
- Artificial Intelligence and Foundation Models: We are investing heavily in machine learning and generative AI technologies. If we fail to develop and integrate competitive AI capabilities that match third-party foundation models, our products, including smartphones and personal computers, could see reduced customer demand. Furthermore, the deployment of consumer AI features exposes us to new liability risks regarding data privacy, hallucinated outputs, and intellectual property claims related to training datasets.
- Regulatory and Sideloading Risks: Regulatory changes in the European Union, including compliance with the Digital Markets Act (DMA), require us to allow alternative app stores (sideloading) and custom web browsers on iOS. These modifications reduce our app store commission revenues, increase the complexity of maintaining OS security, and expose users to higher risks of malware and fraudulent software.
- Cybersecurity and Infrastructure: We host large volumes of user data. We have experienced localized cybersecurity incidents and continue to face persistent threats from state-sponsored entities targeting our cloud infrastructure. Regulatory scrutiny regarding data sovereignty has also increased, raising cloud operating costs.
- Geopolitical and Trade Risks: Trade disputes and national security export controls on semiconductor equipment and software could disrupt our internal silicon development operations and affect global sales.
"""
    },
    "TSLA": {
        "company_name": "Tesla Inc.",
        "years": ("2024", "2025"),
        "2024": """ITEM 1A. RISK FACTORS

Our business operations are subject to multiple industry and execution risks:
- Production Ramp-up: Our growth is highly dependent on ramping up production of the Cybertruck and battery cells (4680 cells) at Gigafactory Texas and Gigafactory Berlin. Manufacturing complexities and equipment delays could limit our delivery capacity and impact operating margins.
- Autopilot and Full Self-Driving (FSD): We offer advanced driver assistance systems. Product liability claims, negative media coverage, or regulatory investigations regarding crashes involving Autopilot or FSD could result in mandatory recalls, brand damage, and legal liabilities.
- Raw Material Costs: Lithium, nickel, and cobalt prices are highly volatile. Supply shortages or trade restrictions could raise battery pack manufacturing costs.
- Global EV Competition: We face increasing competition from both traditional legacy automakers transitioning to electric vehicles and new EV-only brands, particularly in China.
""",
        "2025": """ITEM 1A. RISK FACTORS

Our business operations are subject to multiple industry and execution risks:
- Production and Logistics: Ramping up vehicle programs, including our next-generation low-cost platform, remains critical. Delays in factory tooling, component shortages, or shipping bottlenecks in key shipping lanes could restrict volume growth and increase production cost per vehicle.
- Autopilot, FSD, and Robotaxi Liability: We are actively developing and deploying autonomous driving features. The commercialization of our driverless Robotaxi network exposes us to unprecedented legal liabilities. In the event of accidents, we may be held directly liable as the fleet operator, which could result in substantial litigation expenses, regulatory fines, and operational suspensions. Furthermore, global regulatory frameworks for autonomous vehicles are highly fragmented and subject to sudden changes.
- Raw Material and Energy Supply: Our battery manufacturing relies on supply chains for critical minerals. Increased export restrictions by sourcing countries on rare earth elements and graphite could impact cell production. We have adjusted our battery designs to reduce dependency on volatile minerals, but remain vulnerable to localized trade wars.
- Fleet Cybersecurity: Our vehicles are software-defined and connected. A successful cyberattack targeting our central server infrastructure could compromise fleet control, lock out owners, or leak driver telemetry data, leading to catastrophic reputational damage and regulatory intervention.
- Market Price Competition: The electric vehicle sector is experiencing margin pressure. Competitors have aggressively cut prices, requiring us to manage cost-efficiency and optimize production costs to maintain profitability.
"""
    }
}
