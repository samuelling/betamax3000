import globals from 'globals';
export default [{ files: ['**/*.js'], languageOptions: { ecmaVersion: 2024, sourceType: 'module', globals: { ...globals.browser, __DEV__: 'readonly' } }, rules: { 'no-undef': 'error', 'no-dupe-keys': 'error', 'no-unreachable': 'warn', 'no-const-assign': 'error', 'no-import-assign': 'error', 'no-dupe-class-members': 'error', 'no-redeclare': 'error' } }];
