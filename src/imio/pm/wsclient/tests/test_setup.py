# -*- coding: utf-8 -*-
"""Default and uninstall profiles (F1)."""
from imio.pm.wsclient.browser.settings import IWS4PMClientSettings
from imio.pm.wsclient.config import ACTION_SUFFIX
from imio.pm.wsclient.interfaces import IWS4PMClientLayer
from imio.pm.wsclient.testing import WS4PMClientTestCase
from plone.base.interfaces import INonInstallable
from plone.base.utils import get_installer
from plone.browserlayer.utils import registered_layers
from plone.registry.interfaces import IRegistry
from zope.component import getUtility


class TestInstall(WS4PMClientTestCase):
    def test_browserlayer(self):
        self.assertIn(IWS4PMClientLayer, registered_layers())

    def test_controlpanel(self):
        configlet = [
            action
            for action in self.portal.portal_controlpanel.listActions()
            if action.id == "ws4pmclientsettings"
        ][0]
        self.assertEqual(configlet.title, "WS4PM Client settings")
        self.assertEqual(configlet.permissions, ("Manage portal",))
        self.assertEqual(
            configlet.getActionExpression(),
            "string:${portal_url}/@@ws4pmclient-settings",
        )
        self.assertEqual(configlet.getIconExpression(), "string:send")

    def test_registry(self):
        settings = getUtility(IRegistry).forInterface(IWS4PMClientSettings)
        # defaults of the records not set by the testing layer
        self.assertEqual(settings.pm_timeout, 10)
        self.assertTrue(settings.only_one_sending)
        self.assertTrue(settings.select_all_attachments_by_default)
        self.assertEqual(settings.allowed_annexes_types, [])
        self.assertIsNone(settings.viewlet_display_condition)

    def test_rolemap(self):
        for permission in ("WS Client Access", "WS Client Send"):
            roles = [
                role["name"]
                for role in self.portal.rolesOfPermission(permission)
                if role["selected"]
            ]
            self.assertEqual(sorted(roles), ["Manager", "Member"])

    def test_resources(self):
        # still used by the CSS of plonetheme.imioapps
        self.assertTrue(
            self.portal.restrictedTraverse(
                "++resource++imio.pm.wsclient.images/send_to_plonemeeting.png"
            )
        )

    def test_hidden_profiles(self):
        hidden = getUtility(INonInstallable, name="imio.pm.wsclient")
        self.assertEqual(
            hidden.getNonInstallableProfiles(), ["imio.pm.wsclient:uninstall"]
        )


class TestUninstall(WS4PMClientTestCase):
    def generated_actions(self):
        return [
            action_id
            for action_id in self.portal.portal_actions.object_buttons.objectIds()
            if action_id.startswith(ACTION_SUFFIX)
        ]

    def test_uninstall(self):
        installer = get_installer(self.portal, self.request)
        self.assertTrue(installer.is_product_installed("imio.pm.wsclient"))
        self.assertEqual(len(self.generated_actions()), 2)
        installer.uninstall_product("imio.pm.wsclient")
        self.assertFalse(installer.is_product_installed("imio.pm.wsclient"))
        # browserlayer.xml
        self.assertNotIn(IWS4PMClientLayer, registered_layers())
        # controlpanel.xml
        self.assertNotIn(
            "ws4pmclientsettings",
            [action.id for action in self.portal.portal_controlpanel.listActions()],
        )
        # registry.xml
        prefix = IWS4PMClientSettings.__identifier__
        self.assertEqual(
            [key for key in getUtility(IRegistry).records if key.startswith(prefix)],
            [],
        )
        # rolemap.xml: no more Member, Manager is the default of a permission
        for permission in ("WS Client Access", "WS Client Send"):
            roles = [
                role["name"]
                for role in self.portal.rolesOfPermission(permission)
                if role["selected"]
            ]
            self.assertEqual(roles, ["Manager"])
        # the actions generated from the settings
        self.assertEqual(self.generated_actions(), [])
