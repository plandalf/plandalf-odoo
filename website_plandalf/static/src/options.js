import { BaseOptionComponent } from "@html_builder/core/utils";
import { Plugin } from "@html_editor/plugin";
import { registry } from "@web/core/registry";

class BuyOption extends BaseOptionComponent {
    static template = "website_plandalf.buy";
    static selector = ".s_pd_buy";
}

class CheckoutOption extends BaseOptionComponent {
    static template = "website_plandalf.checkout";
    static selector = ".s_pd_checkout";
}

class TimerOption extends BaseOptionComponent {
    static template = "website_plandalf.timer";
    static selector = ".s_pd_timer";
}

class PlandalfPlugin extends Plugin {
    static id = "plandalf";
    resources = {
        builder_options: [BuyOption, CheckoutOption, TimerOption],
        so_content_addition_selector: [".s_pd_buy", ".s_pd_checkout", ".s_pd_timer"],
    };
}

registry.category("website-plugins").add(PlandalfPlugin.id, PlandalfPlugin);
