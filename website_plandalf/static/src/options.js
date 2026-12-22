import { Plugin } from "@html_editor/plugin";
import { registry } from "@web/core/registry";

class PlandalfPlugin extends Plugin {
    static id = "plandalf";
    resources = {
        so_content_addition_selectors: [".s_pd_buy", ".s_pd_checkout", ".s_pd_timer"],
    };
}

registry.category("website-plugins").add(PlandalfPlugin.id, PlandalfPlugin);
