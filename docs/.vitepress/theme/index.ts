import type { Theme } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import './styles/tokens.css'
import './styles/custom.css'
import Layout from './Layout.vue'

import SignalAtlasHero from './components/SignalAtlasHero.vue'
import FeaturedPlansGrid from './components/FeaturedPlansGrid.vue'
import BrandDirectory from './components/BrandDirectory.vue'
import NodeCoverageMatrix from './components/NodeCoverageMatrix.vue'
import ConfigStructureCheck from './components/ConfigStructureCheck.vue'
import TrafficMultiplierCalculator from './components/TrafficMultiplierCalculator.vue'
import PlanCostCalculator from './components/PlanCostCalculator.vue'
import CompatibilityMatrix from './components/CompatibilityMatrix.vue'
import BrandCompare from './components/BrandCompare.vue'
import HistoricalPerformance from './components/HistoricalPerformance.vue'
import EvidenceGallery from './components/EvidenceGallery.vue'
import DiagnosticFlow from './components/DiagnosticFlow.vue'
import ShortDramaCost from './components/ShortDramaCost.vue'
import SearchDialog from './components/SearchDialog.vue'
import RouteDiagram from './components/RouteDiagram.vue'
import CatalogExplorer from './components/CatalogExplorer.vue'
import BrandProfileHeader from './components/BrandProfileHeader.vue'
import FaqList from './components/FaqList.vue'
import HomePortal from './components/HomePortal.vue'

export default {
  extends: DefaultTheme,
  Layout,
  enhanceApp({ app }) {
    app.component('SignalAtlasHero', SignalAtlasHero)
    app.component('FeaturedPlansGrid', FeaturedPlansGrid)
    app.component('BrandDirectory', BrandDirectory)
    app.component('NodeCoverageMatrix', NodeCoverageMatrix)
    app.component('ConfigStructureCheck', ConfigStructureCheck)
    app.component('TrafficMultiplierCalculator', TrafficMultiplierCalculator)
    app.component('PlanCostCalculator', PlanCostCalculator)
    app.component('CompatibilityMatrix', CompatibilityMatrix)
    app.component('BrandCompare', BrandCompare)
    app.component('HistoricalPerformance', HistoricalPerformance)
    app.component('EvidenceGallery', EvidenceGallery)
    app.component('DiagnosticFlow', DiagnosticFlow)
    app.component('ShortDramaCost', ShortDramaCost)
    app.component('SearchDialog', SearchDialog)
    app.component('RouteDiagram', RouteDiagram)
    app.component('CatalogExplorer', CatalogExplorer)
    app.component('BrandProfileHeader', BrandProfileHeader)
    app.component('FaqList', FaqList)
    app.component('HomePortal', HomePortal)
  },
} satisfies Theme
