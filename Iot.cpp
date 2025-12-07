#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/point-to-point-module.h"
#include "ns3/ndnSIM-module.h"

int main(int argc, char* argv[])
{
    ns3::CommandLine cmd;
    cmd.Parse(argc, argv);

    // 1. Create nodes
    ns3::NodeContainer consumers;
    consumers.Create(5);

    ns3::NodeContainer routers;
    routers.Create(2);

    ns3::NodeContainer producer;
    producer.Create(1);

    // 2. Links
    ns3::PointToPointHelper p2p;
    p2p.SetDeviceAttribute("DataRate", ns3::StringValue("1Mbps"));
    p2p.SetChannelAttribute("Delay", ns3::StringValue("10ms"));

    p2p.Install(consumers.Get(0), routers.Get(0));
    p2p.Install(consumers.Get(1), routers.Get(0));
    p2p.Install(consumers.Get(2), routers.Get(1));
    p2p.Install(consumers.Get(3), routers.Get(1));
    p2p.Install(consumers.Get(4), routers.Get(1));
    p2p.Install(routers.Get(0), producer.Get(0));
    p2p.Install(routers.Get(1), producer.Get(0));

    // 3. NDN stack
    ns3::ndn::StackHelper ndnHelper;
    ndnHelper.SetDefaultRoutes(false);
    ndnHelper.InstallAll();

    // 4. Global routing
    ns3::ndn::GlobalRoutingHelper grHelper;
    grHelper.InstallAll();

    // 5. Strategy
    ns3::ndn::StrategyChoiceHelper::InstallAll(
        "/iot", "/localhost/nfd/strategy/best-route");

    // 6. Consumers
    ns3::ndn::AppHelper consumerHelper("ns3::ndn::ConsumerCbr");
    consumerHelper.SetPrefix("/iot/data");
    consumerHelper.SetAttribute("Frequency", ns3::StringValue("1"));

    for (uint32_t i = 0; i < consumers.GetN(); i++)
        consumerHelper.Install(consumers.Get(i));

    // 7. Producer
    ns3::ndn::AppHelper producerHelper("ns3::ndn::Producer");
    producerHelper.SetPrefix("/iot/data");
    producerHelper.SetAttribute("PayloadSize", ns3::StringValue("512"));
    producerHelper.Install(producer.Get(0));

    // Tell global router the prefix
    grHelper.AddOrigins("/iot/data", producer.Get(0));

    ns3::ndn::GlobalRoutingHelper::CalculateRoutes();

    // 8. Tracers
    ns3::ndn::L3RateTracer::InstallAll("results/l3-rate-trace.txt", ns3::Seconds(1.0));
    ns3::ndn::CsTracer::InstallAll("results/cs-trace.txt", ns3::Seconds(1.0));
    ns3::ndn::AppDelayTracer::InstallAll("results/delay-trace.txt");

    // 9. Run simulation
    ns3::Simulator::Stop(ns3::Seconds(20.0));
    ns3::Simulator::Run();
    ns3::Simulator::Destroy();

    return 0;
}













#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/point-to-point-module.h"
#include "ns3/ndnSIM-module.h"
#include <cstdlib> // for rand()

int main(int argc, char* argv[])
{
    ns3::CommandLine cmd;
    cmd.Parse(argc, argv);

    ns3::SeedManager::SetSeed(time(nullptr)); // random seed

    // 1. Create nodes
    ns3::NodeContainer consumers;
    consumers.Create(5);

    ns3::NodeContainer routers;
    routers.Create(2);

    ns3::NodeContainer producer;
    producer.Create(1);

    // 2. Links with limited bandwidth to show congestion
    ns3::PointToPointHelper p2p;
    p2p.SetDeviceAttribute("DataRate", ns3::StringValue("500kbps")); // low bandwidth
    p2p.SetChannelAttribute("Delay", ns3::StringValue("20ms"));

    p2p.Install(consumers.Get(0), routers.Get(0));
    p2p.Install(consumers.Get(1), routers.Get(0));
    p2p.Install(consumers.Get(2), routers.Get(1));
    p2p.Install(consumers.Get(3), routers.Get(1));
    p2p.Install(consumers.Get(4), routers.Get(1));
    p2p.Install(routers.Get(0), producer.Get(0));
    p2p.Install(routers.Get(1), producer.Get(0));

    // 3. NDN stack
    ns3::ndn::StackHelper ndnHelper;
    ndnHelper.SetDefaultRoutes(false);
    ndnHelper.InstallAll();

    // 4. Global routing
    ns3::ndn::GlobalRoutingHelper grHelper;
    grHelper.InstallAll();

    // 5. Strategy
    ns3::ndn::StrategyChoiceHelper::InstallAll(
        "/iot", "/localhost/nfd/strategy/best-route");

    // 6. Consumers (using CBR with randomized frequencies)
    ns3::ndn::AppHelper consumerHelper("ns3::ndn::ConsumerCbr");
    consumerHelper.SetPrefix("/iot/data");

    for (uint32_t i = 0; i < consumers.GetN(); i++) {
        // Random frequency between 1 and 50 packets/sec to simulate bursts
        double freq = 1 + (rand() % 50);
        consumerHelper.SetAttribute("Frequency", ns3::StringValue(std::to_string(freq)));
        consumerHelper.Install(consumers.Get(i));
    }

    // 7. Producer
    ns3::ndn::AppHelper producerHelper("ns3::ndn::Producer");
    producerHelper.SetPrefix("/iot/data");
    producerHelper.SetAttribute("PayloadSize", ns3::StringValue("1024")); // bigger payload
    producerHelper.Install(producer.Get(0));

    // Tell global router the prefix
    grHelper.AddOrigins("/iot/data", producer.Get(0));
    ns3::ndn::GlobalRoutingHelper::CalculateRoutes();

    // 8. Tracers
    ns3::ndn::L3RateTracer::InstallAll("results/l3-rate-trace.txt", ns3::Seconds(0.5));
    ns3::ndn::CsTracer::InstallAll("results/cs-trace.txt", ns3::Seconds(0.5));
    ns3::ndn::AppDelayTracer::InstallAll("results/delay-trace.txt");

    // 9. Run simulation
    ns3::Simulator::Stop(ns3::Seconds(20.0));
    ns3::Simulator::Run();
    ns3::Simulator::Destroy();

    return 0;
}
