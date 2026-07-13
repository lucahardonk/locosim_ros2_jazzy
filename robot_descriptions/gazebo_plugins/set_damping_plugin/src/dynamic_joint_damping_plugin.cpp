// ROS2 / Gazebo Harmonic migration
// -----------------------------------------------------------------------------
// Original: Gazebo Classic ModelPlugin exposing a ROS1 service
//           "/set_joint_damping" (set_damping_plugin/SetFloat) that set the
//           damping of every joint in the model at runtime.
//
// Ported to a Gazebo Sim (Harmonic / gz-sim8) System plugin. Runtime control is
// exposed through a gz-transport service "/set_joint_damping" taking a
// gz.msgs.Double request { data: damping }. Harmonic-native only (Classic EOL).
// A ROS2 bridge node can forward a ROS2 service call to this gz service
// (see README_ROS2_MIGRATION.md).
// -----------------------------------------------------------------------------

#include <gz/sim/System.hh>
#include <gz/sim/Model.hh>
#include <gz/sim/Joint.hh>
#include <gz/sim/components/Joint.hh>
#include <gz/sim/components/JointType.hh>
#include <gz/sim/components/JointAxis.hh>
#include <gz/sim/components/Name.hh>
#include <gz/plugin/Register.hh>
#include <gz/transport/Node.hh>
#include <gz/msgs/double.pb.h>
#include <gz/msgs/boolean.pb.h>

#include <mutex>
#include <vector>
#include <string>

namespace set_damping_plugin
{
  class SetDampingPlugin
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
        gzerr << "[SetDampingPlugin] Plugin must be attached to a model entity."
              << std::endl;
        return;
      }

      const std::string service = "/set_joint_damping";
      this->node.Advertise(service, &SetDampingPlugin::OnSetDamping, this);
      gzmsg << "[SetDampingPlugin] loaded; gz service ready at " << service
            << " (payload gz.msgs.Double { data: damping })" << std::endl;
    }

    void PreUpdate(const gz::sim::UpdateInfo &/*_info*/,
                   gz::sim::EntityComponentManager &_ecm) override
    {
      std::lock_guard<std::mutex> lock(this->mutex);
      if (!this->pending)
        return;
      this->pending = false;

      auto joints = this->model.Joints(_ecm);
      int updated = 0;
      for (const auto &jointEntity : joints)
      {
        auto axisComp =
            _ecm.Component<gz::sim::components::JointAxis>(jointEntity);
        if (!axisComp)
          continue;
        sdf::JointAxis axis = axisComp->Data();
        axis.SetDamping(this->targetDamping);
        axisComp->Data() = axis;
        _ecm.SetChanged(jointEntity,
                        gz::sim::components::JointAxis::typeId,
                        gz::sim::ComponentState::OneTimeChange);
        ++updated;
      }
      gzmsg << "[SetDampingPlugin] Damping set to " << this->targetDamping
            << " on " << updated << " joints." << std::endl;
    }

  private:
    bool OnSetDamping(const gz::msgs::Double &_req, gz::msgs::Boolean &_res)
    {
      std::lock_guard<std::mutex> lock(this->mutex);
      this->targetDamping = _req.data();
      this->pending = true;
      _res.set_data(true);
      return true;
    }

    gz::sim::Model model{gz::sim::kNullEntity};
    gz::transport::Node node;
    std::mutex mutex;
    bool pending{false};
    double targetDamping{0.0};
  };
}

GZ_ADD_PLUGIN(set_damping_plugin::SetDampingPlugin,
              gz::sim::System,
              set_damping_plugin::SetDampingPlugin::ISystemConfigure,
              set_damping_plugin::SetDampingPlugin::ISystemPreUpdate)
GZ_ADD_PLUGIN_ALIAS(set_damping_plugin::SetDampingPlugin,
                    "set_damping_plugin::SetDampingPlugin")
