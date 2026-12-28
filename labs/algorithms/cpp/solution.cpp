#include <algorithm>
#include <functional>
#include <list>
#include <map>
#include <queue>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using Values = std::vector<int>;

Values solve(const std::string& name, int k, const Values& a) {
    const int n = static_cast<int>(a.size());
    Values answer;
    if (name == "window") {
        if (k <= 0 || k > n) return {};
        int sum = 0, best = 0;
        for (int i = 0; i < n; ++i) {
            sum += a[i];
            if (i >= k) sum -= a[i - k];
            if (i >= k - 1) best = std::max(sum, best);
        }
        return {best};
    }
    if (name == "unique") {
        std::unordered_set<int> seen;
        for (int x : a) if (seen.insert(x).second) answer.push_back(x);
    } else if (name == "lower") {
        int lo = 0, hi = n;
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            if (a[mid] < k) lo = mid + 1;
            else hi = mid;
        }
        return {lo};
    } else if (name == "rank") {
        for (int i = 0; i < n; ++i) answer.push_back(i);
        std::sort(answer.begin(), answer.end(), [&](int i, int j){
            if (a[i] != a[j]) return a[i] > a[j];
            return i < j;
        });
    } else if (name == "fifo") {
        Values in, out;
        for (int x : a) {
            if (x >= 0) { in.push_back(x); continue; }
            if (out.empty()) {
                while (!in.empty()) {
                    out.push_back(in.back());
                    in.pop_back();
                }
            }
            if (out.empty()) answer.push_back(-1);
            else { answer.push_back(out.back()); out.pop_back(); }
        }
    } else if (name == "top") {
        if (k <= 0) return {};
        std::priority_queue<int, Values, std::greater<int>> heap;
        for (int value : a) {
            heap.push(value);
            if (static_cast<int>(heap.size()) > k) heap.pop();
        }
        while (!heap.empty()) { answer.push_back(heap.top()); heap.pop(); }
        std::reverse(answer.begin(), answer.end());
    } else if (name == "reverse") {
        // -1 stands for a null link. References are indices into stable storage.
        Values next(n);
        for (int i = 0; i < n; ++i) next[i] = i + 1 < n ? i + 1 : -1;
        int prev = -1, cur = n == 0 ? -1 : 0;
        while (cur != -1) {
            const int following = next[cur];
            next[cur] = prev;
            prev = cur;
            cur = following;
        }
        for (int i = prev; i != -1; i = next[i]) answer.push_back(a[i]);
    } else if (name == "lru") {
        if (k <= 0) return {};
        std::list<int> recent;
        std::unordered_map<int, std::list<int>::iterator> index;
        for (int x : a) {
            auto it = index.find(x);
            if (it != index.end()) recent.erase(it->second);
            recent.push_front(x);
            index[x] = recent.begin();
            if (static_cast<int>(recent.size()) > k) {
                index.erase(recent.back());
                recent.pop_back();
            }
        }
        answer.assign(recent.begin(), recent.end());
    } else if (name == "tree") {
        // Insert times, then answer "what was the last time <= k?"
        std::map<int, int> time_count;
        for (int x : a) ++time_count[x];
        auto it = time_count.upper_bound(k);
        if (it == time_count.begin()) return {};
        --it;
        return {it->first, it->second};
    } else if (name == "hops") {
        if (k < 1 || n % 2 != 0) return {-1};
        std::vector<Values> graph(k);
        for (int i = 0; i < n; i += 2) {
            if (a[i] < 0 || a[i] >= k || a[i+1] < 0 || a[i+1] >= k) return {-1};
            graph[a[i]].push_back(a[i+1]);
        }
        Values distance(k, -1);
        distance[0] = 0;
        std::queue<int> todo;
        todo.push(0);
        while (!todo.empty()) {
            int u = todo.front();
            todo.pop();
            for (int v : graph[u]) if (distance[v] == -1) {
                distance[v] = distance[u] + 1;
                todo.push(v);
            }
        }
        return {distance.back()};
    } else if (name == "cost") {
        // Nonnegative costs. Reach last position from 0, jump one or two positions.
        if (n == 0) return {};
        int two = a[0], one = a[0];
        for (int i = 1; i < n; ++i) {
            const int here = a[i] + std::min(one, two);
            two = one;
            one = here;
        }
        return {one};
    }
    return answer;
}
