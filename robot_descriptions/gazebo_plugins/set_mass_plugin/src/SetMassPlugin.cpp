// ROS2 / Gazebo Harmonic migration
// -----------------------------------------------------------------------------
// Original: Gazebo Classic ModelPlugin exposing a ROS1 service "/set_mass"
//           (gazebo_msgs/SetLinkProperties) to change a link mass at runtime.
//
// Ported to a Gazebo Sim (Harmonic / gz-sim8) System plugin. Runtime control is
// exposed through a gz-transport service "/set_mass" taking a gz.msgs.StringMsg
// payload formatted as "<link_name>:<mass>". A thin ROS2 bridge node can call
// this gz service (see README_ROS2_MIGRATION.md). Harmonic-native only
// (Gazebo Classic is EOL).
// -----------------------------------------------------------------------------

#include <gz/sim/System.hh>
#include <gz/sim/Model.hh>
#include <gz/sim/Link.hh>
#include <gz/sim/Util.hh>
#include <gz/sim/components/Inertial.hh>
#include <gz/plugin/Register.hh>
#include <gz/transport/Node.hh>
#include <gz/msgs/stringmsg.pb.h>
#include <gz/msgs/boolean.pb.h>

#include <mutex>
#include <string>
#include <sstream>
#include <iostream>

namespace set_mass_plugin
{
  class SetMassPlugin
      : public gz::sim::System,
        public gz::sim::ISystemConfigure,
        public gz::sim::ISystemPreUpdate
  {
  public:
    void Configure(const gz::sim::Entity &_entity,
                   const std::shared_ptr<const sdf::Element> &/*_sdf*/,
                   gz::sim::EntityComponentManager &_ecm,
                   gz::sim::EventManager &/*_eventMgr*/) override
    {
      this->model = gz::sim::Model(_entity);
      if (!this->model.Valid(_ecm))
      {
        gzerr << "[SetMassPlugin] Plugin must be attached to a model entity."
              << std::endl;
        return;
      }

      const std::string service = "/set_mass";
      this->node.Advertise(service, &SetMassPlugin::OnSetMass, this);
      gzmsg << "[SetMassPlugin] loaded; gz service ready at " << service
            << " (payload StringMsg '<link_name>:<mass>')" << std::endl;
    }

    void PreUpdate(const gz::sim::UpdateInfo &/*_info*/,
                   gz::sim::EntityComponentManager &_ecm) override
    {
      std::lock_guard<std::mutex> lock(this->mutex);
      if (!this->pending)
        return;
      this->pending = false;

      gz::sim::Link link(this->model.LinkByName(_ecm, this->targetLink));
      if (!link.Valid(_ecm))
      {
        gzerr << "[SetMassPlugin] Link not found: " << this->targetLink
              << std::endl;
        return;
      }

      auto inertialComp =
          _ecm.Component<gz::sim::components::Inertial>(link.Entity());
      if (!inertialComp)
      {
        gzerr << "[SetMassPlugin] Link has no inertial component: "
              << this->targetLink << std::endl;
        return;
      }

      auto inertial = inertialComp->Data();
      inertial.SetMassMatrix(gz::math::MassMatrix3d(
          this->targetMass, inertial.MassMatrix().DiagonalMoments(),
          inertial.MassMatrix().OffDiagonalMoments()));
      inertialComp->Data() = inertial;
      _ecm.SetChanged(link.Entity(),
                      gz::sim::components::Inertial::typeId,
                      gz::sim::ComponentState::OneTimeChange);
      gzmsg << "[SetMassPlugin] Link '" << this->targetLink
            << "' mass set to " << this->targetMass << std::endl;
    }

  private:
    bool OnSetMass(const gz::msgs::StringMsg &_req, gz::msgs::Boolean &_res)
    {
      const std::string &payload = _req.data();
      auto sep = payload.find(':');
      if (sep == std::string::npos)
      {
        gzerr << "[SetMassPlugin] Bad payload (expected '<link>:<mass>'): "
              << payload << std::endl;
        _res.set_data(false);
        return true;
      }
      std::lock_guard<std::mutex> lock(this->mutex);
      this->targetLink = payload.substr(0, sep);
      try
      {
        this->targetMass = std::stod(payload.substr(sep + 1));
      }
      catch (const std::exception &e)
      {
        gzerr << "[SetMassPlugin] Bad mass value: " << e.what() << std::endl;
        _res.set_data(false);
        return true;
      }
      this->pending = true;
      _res.set_data(true);
      return true;
    }

    gz::sim::Model model{gz::sim::kNullEntity};
    gz::transport::Node node;
    std::mutex mutex;
    bool pending{false};
    std::string targetLink;
    double targetMass{0.0};
  };
}

GZ_ADD_PLUGIN(set_mass_plugin::SetMassPlugin,
              gz::sim::System,
              set_mass_plugin::SetMassPlugin::ISystemConfigure,
              set_mass_plugin::SetMassPlugin::ISystemPreUpdate)
GZ_ADD_PLUGIN_ALIAS(set_mass_plugin::SetMassPlugin,
                    "set_mass_plugin::SetMassPlugin")
