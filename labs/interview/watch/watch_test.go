// 在同一进程中启动客户端和服务端。bufconn 没有操作系统监听端口。
// 复用 gRPC 自带的 Health 服务定义，无需生成协议代码。
package watch

import (
	"context"
	"errors"
	"net"
	"testing"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/credentials/insecure"
	pb "google.golang.org/grpc/health/grpc_health_v1"
	"google.golang.org/grpc/status"
	"google.golang.org/grpc/test/bufconn"
)

type probe struct {
	pb.UnimplementedHealthServer
	stopped chan error // 每次只建一条流，容量 1 让服务端不必等测试代码来读
}

// 一问一答。先做这一轮，避免把首次建连时间算成流的观察时间。
func (p *probe) Check(context.Context, *pb.HealthCheckRequest) (*pb.HealthCheckResponse, error) {
	return &pb.HealthCheckResponse{Status: pb.HealthCheckResponse_SERVING}, nil
}

// 一问多答的接口。初次通知后状态一直没变，等待调用者离开或截止。
func (p *probe) Watch(_ *pb.HealthCheckRequest, stream grpc.ServerStreamingServer[pb.HealthCheckResponse]) error {
	ctx := stream.Context()
	if err := stream.Send(&pb.HealthCheckResponse{Status: pb.HealthCheckResponse_SERVING}); err != nil {
		return err
	}
	<-ctx.Done()
	p.stopped <- ctx.Err()
	return status.FromContextError(ctx.Err()).Err()
}

func TestWatch(t *testing.T) {
	for _, manual := range []bool{true, false} {
		name := "deadline"
		if manual {
			name = "cancel"
		}
		t.Run(name, func(t *testing.T) {
			wire := bufconn.Listen(1 << 16)
			svc := &probe{stopped: make(chan error, 1)}
			server := grpc.NewServer()
			pb.RegisterHealthServer(server, svc)
			exited := make(chan error, 1)
			go func() { exited <- server.Serve(wire) }()
			defer func() {
				server.Stop()
				if err := <-exited; err != nil && !errors.Is(err, grpc.ErrServerStopped) {
					t.Errorf("serve: %v", err)
				}
			}()
			// 只在这对内存端点之间演示。没有访问外部服务，不把它用作生产配置。
			conn, err := grpc.NewClient("passthrough:///classroom",
				grpc.WithContextDialer(func(ctx context.Context, _ string) (net.Conn, error) {
					return wire.DialContext(ctx)
				}), grpc.WithTransportCredentials(insecure.NewCredentials()))
			if err != nil {
				t.Fatal(err)
			}
			defer conn.Close()
			client := pb.NewHealthClient(conn)
			setup, release := context.WithTimeout(context.Background(), 5*time.Second)
			reply, err := client.Check(setup, &pb.HealthCheckRequest{})
			release()
			if err != nil || reply.GetStatus() != pb.HealthCheckResponse_SERVING {
				t.Fatalf("check=%v err=%v", reply, err)
			}

			budget, want := time.Second, codes.DeadlineExceeded
			if manual {
				budget, want = 5*time.Second, codes.Canceled
			}
			ctx, cancel := context.WithTimeout(context.Background(), budget)
			defer cancel()
			stream, err := client.Watch(ctx, &pb.HealthCheckRequest{})
			if err != nil {
				t.Fatal(err)
			}
			first, err := stream.Recv()
			if err != nil || first.GetStatus() != pb.HealthCheckResponse_SERVING {
				t.Fatalf("first=%v err=%v", first, err)
			}

			if manual {
				cancel()
			}
			_, err = stream.Recv()
			if status.Code(err) != want {
				t.Fatalf("code=%s want=%s err=%v", status.Code(err), want, err)
			}

			// 客户端返回了还不够，必须看见服务端也观察到停止信号。
			select {
			case reason := <-svc.stopped:
				if !errors.Is(reason, context.Canceled) && !errors.Is(reason, context.DeadlineExceeded) {
					t.Fatalf("server reason=%v", reason)
				}
				t.Logf("first=%s client=%s server=%v", first.GetStatus(), status.Code(err), reason)
			case <-time.After(3 * time.Second):
				t.Fatal("missing server stop signal")
			}
		})
	}
}
