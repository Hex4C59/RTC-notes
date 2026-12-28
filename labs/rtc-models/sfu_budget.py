"""给定订阅和层依赖的教学模型，不模拟真实转发、网络或 CPU。单位 Mbit/s。"""
import json

def full_subscription(n, rate):
    return dict(ingress=n*rate, egress=n*(n-1)*rate, per_client_upload=rate,
                per_client_download=(n-1)*rate)

def select_svc(increments, budget):
    total = 0
    chosen = []
    for i, rate in enumerate(increments):
        if total + rate > budget + 1e-12:
            break
        total += rate
        chosen.append(i)
    return dict(layers=chosen, total=round(total, 6))

def select_simulcast(rates, budget):
    candidates = [r for r in rates if r <= budget]
    return max(candidates, default=0)

if __name__ == '__main__':
    rates = [.2, .6, 1.5]
    selected = {name: select_simulcast(rates, budget) for name, budget in [('B', .3), ('C', .8)]}
    print(json.dumps(dict(full_four=full_subscription(4, 1),
                          one_publisher_simulcast=dict(ingress=sum(rates), selected=selected,
                                                       egress=round(sum(selected.values()), 6)),
                          svc_budget_06=select_svc([.2, .3, .5], .6),
                          svc_budget_04=select_svc([.2, .3, .5], .4),
                          cascade=dict(one_cross_region_copy=1, three_local_subscribers=3)), indent=2))
