// 只由同目录的 kafka_lab.py 运行。每组同一分区、相同的四条输入。
// 先启动一次 JVM 做到指定位置，再启动另一个 JVM 核对恢复点。
import java.nio.file.FileAlreadyExistsException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.concurrent.TimeUnit;

import org.apache.kafka.clients.admin.Admin;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.clients.consumer.OffsetAndMetadata;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.TopicPartition;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.apache.kafka.common.serialization.StringSerializer;

public final class Offsets {
    private final String endpoint;
    private final String topic;
    private final TopicPartition partition;

    private Offsets(int port, String id) {
        endpoint = "127.0.0.1:" + port;
        topic = "classroom-" + id;
        partition = new TopicPartition(topic, 0);
    }

    private Properties properties() {
        var p = new Properties();
        p.put("bootstrap.servers", endpoint);
        p.put("default.api.timeout.ms", "20000");
        p.put("request.timeout.ms", "10000");
        return p;
    }

    private void checkCluster(String id, boolean first) throws Exception {
        try (var admin = Admin.create(properties())) {
            String actual = admin.describeCluster().clusterId().get(18, TimeUnit.SECONDS);
            if (!id.equals(actual)) {
                throw new IllegalStateException("unexpected broker, stop before writing");
            }
            if (first) {
                admin.createTopics(List.of(new NewTopic(topic, 1, (short) 1)))
                    .all().get(15, TimeUnit.SECONDS);
            }
        }
    }

    private void seed() throws Exception {
        var p = new Properties();
        p.put("bootstrap.servers", endpoint);
        p.put("max.block.ms", "15000");
        p.put("acks", "all");
        try (var writer = new KafkaProducer<>(p, new StringSerializer(), new StringSerializer())) {
            for (int i = 0; i < 4; i++) {
                var row = new ProducerRecord<>(topic, 0, "room-7", "event-" + i);
                long offset = writer.send(row).get(15, TimeUnit.SECONDS).offset();
                if (offset != i) throw new IllegalStateException("unexpected seed offset " + offset);
            }
        }
    }

    private KafkaConsumer<String, String> open(String group) {
        var p = properties();
        p.put("group.id", topic + "-" + group);
        p.put("enable.auto.commit", "false");
        p.put("auto.offset.reset", "earliest");
        p.put("max.poll.records", "1"); // 为了逐条停下来观察，限制每轮取出的数量
        var c = new KafkaConsumer<>(p, new StringDeserializer(), new StringDeserializer());
        c.subscribe(List.of(topic));
        return c;
    }

    private ConsumerRecord<String, String> next(KafkaConsumer<String, String> c, int index) {
        long start = System.nanoTime();
        while (System.nanoTime() - start < TimeUnit.SECONDS.toNanos(22)) {
            var rows = c.poll(Duration.ofMillis(250));
            if (rows.isEmpty()) continue;
            var r = rows.iterator().next();
            if (r.partition() != 0 || r.offset() != index || !r.value().equals("event-" + index)) {
                throw new IllegalStateException("expected offset " + index + ", received " + r);
            }
            return r;
        }
        throw new IllegalStateException("missing record " + index);
    }

    private void commit(KafkaConsumer<String, String> c, long nextOffset) {
        // 样例里连续写入 0..3，未启用事务或压缩，恢复位置可以按现有记录逐项检查。
        c.commitSync(Map.of(partition, new OffsetAndMetadata(nextOffset)));
    }

    private static boolean apply(String group, ConsumerRecord<String, String> r) throws Exception {
        // 同一事件只允许建一次目录。这个极小的副作用用来观察重放，不代表跨库事务。
        try {
            Files.createDirectory(Path.of("results", group, r.value()));
            return true;
        } catch (FileAlreadyExistsException expected) {
            return false;
        }
    }

    private void pauseAfterOne(String mode) throws Exception {
        Files.createDirectory(Path.of("results", mode));
        try (var c = open(mode)) {
            if (!apply(mode, next(c, 0))) throw new IllegalStateException("unexpected repeat");
            commit(c, 1);
            var second = next(c, 1);
            // 三组都取出了 1。区别在于停下前到底做了哪两步。
            boolean applied = !mode.equals("early");
            if (applied && !apply(mode, second)) throw new IllegalStateException("unexpected repeat");
            if (!mode.equals("late")) commit(c, 2);
            System.out.printf("pause %s polled=1 applied=%s committed=%d%n",
                    mode, applied, mode.equals("late") ? 1 : 2);
        }
    }

    private void resume(String mode) throws Exception {
        int start = mode.equals("late") ? 1 : 2;
        int duplicates = 0;
        try (var c = open(mode)) {
            for (int i = start; i < 4; i++) {
                var record = next(c, i);  // 核对真实返回的第一条，未调用 seek
                if (!apply(mode, record)) duplicates++;
                commit(c, i + 1L);
            }
        }
        boolean missing = !Files.isDirectory(Path.of("results", mode, "event-1"));
        long count;
        try (var files = Files.list(Path.of("results", mode))) {
            count = files.count();
        }
        if (duplicates != (mode.equals("late") ? 1 : 0) ||
            missing != mode.equals("early") || count != (missing ? 3 : 4)) {
            throw new IllegalStateException("unexpected results for " + mode);
        }
        System.out.printf("resume %s first=%d duplicates=%d missing1=%s results=%d%n",
                mode, start, duplicates, missing, count);
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 3 || !args[1].matches("[A-Za-z0-9_-]{22}") ||
            !List.of("pause", "resume").contains(args[2])) {
            throw new IllegalArgumentException("start with kafka_lab.py");
        }
        boolean first = args[2].equals("pause");
        var demo = new Offsets(Integer.parseInt(args[0]), args[1]);
        demo.checkCluster(args[1], first);
        if (first) {
            demo.seed();
            Files.createDirectory(Path.of("results"));
        }
        for (String mode : List.of("late", "early", "ordered")) {
            if (first) demo.pauseAfterOne(mode);
            else demo.resume(mode);
        }
    }
}
