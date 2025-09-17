import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Switch } from '@/components/ui/switch.jsx'
import { Slider } from '@/components/ui/slider.jsx'
import { Label } from '@/components/ui/label.jsx'
import { Upload, BarChart3, PieChart, TrendingUp, DollarSign, Moon, Sun, FileText, Download } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart as RechartsPieChart, Pie, Cell, LineChart, Line, Area, AreaChart } from 'recharts'
import baiFundsLogoLight from './assets/BAI-Funds-Logo-LightMode.png'
import baiFundsLogoDark from './assets/BAI-Funds-Logo-DarkMode.png'
import './App.css'

// Mock data for demonstration
const mockFactorData = [
  { name: 'Growth', value: 0.35, allocation: 35 },
  { name: 'Real Rates', value: 0.25, allocation: 25 },
  { name: 'Inflation', value: 0.20, allocation: 20 },
  { name: 'Credit', value: 0.20, allocation: 20 }
]

const mockAssetAllocation = [
  { name: 'US Equity - Large Cap', weight: 0.28, beta: 0.045, alpha: 0.015, total: 0.060 },
  { name: 'Non-US Equity - Developed', weight: 0.15, beta: 0.042, alpha: 0.018, total: 0.060 },
  { name: 'Non-US Equity - Emerging', weight: 0.08, beta: 0.048, alpha: 0.012, total: 0.060 },
  { name: 'US Treasuries - Long Duration', weight: 0.26, beta: 0.032, alpha: 0.004, total: 0.036 },
  { name: 'US Corporate Bonds - Long Duration', weight: 0.10, beta: 0.035, alpha: 0.006, total: 0.041 },
  { name: 'TIPS (Inflation-Protected)', weight: 0.08, beta: 0.030, alpha: 0.006, total: 0.036 },
  { name: 'Real Estate', weight: 0.08, beta: 0.040, alpha: 0.017, total: 0.057 },
  { name: 'Hedge Funds', weight: 0.12, beta: 0.025, alpha: 0.031, total: 0.056 },
  { name: 'Infrastructure', weight: 0.10, beta: 0.038, alpha: 0.019, total: 0.057 },
  { name: 'Private Equity', weight: 0.07, beta: 0.055, alpha: 0.017, total: 0.072 },
  { name: 'Private Debt', weight: 0.06, beta: 0.035, alpha: 0.015, total: 0.050 }
]

const mockRiskMetrics = [
  { metric: 'Portfolio Volatility', value: '12.5%', change: '+0.2%' },
  { metric: 'Sharpe Ratio', value: '0.85', change: '+0.05' },
  { metric: 'Max Drawdown', value: '-8.2%', change: '-0.3%' },
  { metric: 'Beta to Market', value: '0.72', change: '+0.01' }
]

const mockPerformanceData = [
  { period: '2020', systematic: 0.045, idiosyncratic: 0.015, total: 0.060 },
  { period: '2021', systematic: 0.052, idiosyncratic: 0.018, total: 0.070 },
  { period: '2022', systematic: 0.038, idiosyncratic: 0.012, total: 0.050 },
  { period: '2023', systematic: 0.048, idiosyncratic: 0.017, total: 0.065 },
  { period: '2024', systematic: 0.045, idiosyncratic: 0.015, total: 0.060 }
]

const COLORS = ['#4395C8', '#0B4A72', '#12314A', '#0F2538']

function App() {
  const [isDarkMode, setIsDarkMode] = useState(false)
  const [selectedTab, setSelectedTab] = useState('overview')
  const [factorSensitivity, setFactorSensitivity] = useState([1.0])
  const [uploadedFiles, setUploadedFiles] = useState([])

  useEffect(() => {
    if (isDarkMode) {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }
  }, [isDarkMode])

  const handleFileUpload = (event) => {
    const files = Array.from(event.target.files)
    setUploadedFiles(prev => [...prev, ...files.map(file => ({ name: file.name, size: file.size, type: file.type }))])
  }

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-card border border-border rounded-lg p-3 shadow-lg">
          <p className="font-medium">{`${label}`}</p>
          {payload.map((entry, index) => (
            <p key={index} style={{ color: entry.color }}>
              {`${entry.dataKey}: ${(entry.value * 100).toFixed(1)}%`}
            </p>
          ))}
        </div>
      )
    }
    return null
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <img 
                src={isDarkMode ? baiFundsLogoDark : baiFundsLogoLight} 
                alt="BAI Funds Logo" 
                className="h-12 w-auto"
              />
              <div>
                <h1 className="text-2xl font-bold text-foreground">Financial Analytics Dashboard</h1>
                <p className="text-sm text-muted-foreground">BAI Funds</p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <Sun className="h-4 w-4" />
                <Switch
                  checked={isDarkMode}
                  onCheckedChange={setIsDarkMode}
                />
                <Moon className="h-4 w-4" />
              </div>
              <Button variant="outline" size="sm">
                <Download className="h-4 w-4 mr-2" />
                Export Report
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        <Tabs value={selectedTab} onValueChange={setSelectedTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-6">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="upload">Data Upload</TabsTrigger>
            <TabsTrigger value="factors">Factor Analysis</TabsTrigger>
            <TabsTrigger value="allocation">Asset Allocation</TabsTrigger>
            <TabsTrigger value="risk">Risk Metrics</TabsTrigger>
            <TabsTrigger value="performance">Performance</TabsTrigger>
          </TabsList>

          {/* Overview Tab */}
          <TabsContent value="overview" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Total Portfolio Value</CardTitle>
                  <DollarSign className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">$247.2B</div>
                  <p className="text-xs text-muted-foreground">+2.4% from last quarter</p>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Expected Return</CardTitle>
                  <TrendingUp className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">6.2%</div>
                  <p className="text-xs text-muted-foreground">10-year geometric</p>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Risk Level</CardTitle>
                  <BarChart3 className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">12.5%</div>
                  <p className="text-xs text-muted-foreground">Portfolio volatility</p>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Sharpe Ratio</CardTitle>
                  <PieChart className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">0.85</div>
                  <p className="text-xs text-muted-foreground">Risk-adjusted return</p>
                </CardContent>
              </Card>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>Factor Allocation</CardTitle>
                  <CardDescription>Portfolio exposure to macroeconomic factors</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <RechartsPieChart>
                      <Pie
                        data={mockFactorData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                      >
                        {mockFactorData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </RechartsPieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Asset Performance Attribution</CardTitle>
                  <CardDescription>Beta vs Alpha contributions</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={mockAssetAllocation.slice(0, 6)}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                      <YAxis />
                      <Tooltip content={<CustomTooltip />} />
                      <Legend />
                      <Bar dataKey="beta" stackId="a" fill="#4395C8" name="Beta" />
                      <Bar dataKey="alpha" stackId="a" fill="#0B4A72" name="Alpha" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Data Upload Tab */}
          <TabsContent value="upload" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Data Upload</CardTitle>
                <CardDescription>Upload your financial data files for analysis</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="border-2 border-dashed border-border rounded-lg p-8 text-center">
                  <Upload className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
                  <h3 className="text-lg font-medium mb-2">Drag & Drop Files</h3>
                  <p className="text-muted-foreground mb-4">
                    Upload Excel files (.xlsx) or CSV files for analysis
                  </p>
                  <input
                    type="file"
                    multiple
                    accept=".xlsx,.xls,.csv"
                    onChange={handleFileUpload}
                    className="hidden"
                    id="file-upload"
                  />
                  <label htmlFor="file-upload">
                    <Button variant="outline" className="cursor-pointer">
                      Select Files
                    </Button>
                  </label>
                </div>

                {uploadedFiles.length > 0 && (
                  <div className="space-y-2">
                    <h4 className="font-medium">Uploaded Files:</h4>
                    {uploadedFiles.map((file, index) => (
                      <div key={index} className="flex items-center justify-between p-3 border border-border rounded-lg">
                        <div className="flex items-center space-x-3">
                          <FileText className="h-5 w-5 text-muted-foreground" />
                          <div>
                            <p className="font-medium">{file.name}</p>
                            <p className="text-sm text-muted-foreground">
                              {(file.size / 1024 / 1024).toFixed(2)} MB
                            </p>
                          </div>
                        </div>
                        <Badge variant="secondary">Ready</Badge>
                      </div>
                    ))}
                  </div>
                )}

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-lg">Expected Files</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ul className="space-y-2 text-sm">
                        <li>• CMA_YYYY.xlsx (Capital Market Assumptions)</li>
                        <li>• Preqin Indices All.xlsx</li>
                        <li>• BBG Public Credit.xlsx</li>
                        <li>• Macro Factor.xlsx</li>
                        <li>• FTSE Long Fed Index.csv</li>
                        <li>• factor_definition.xlsx</li>
                      </ul>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader>
                      <CardTitle className="text-lg">Data Validation</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="text-sm">Date Range Validation</span>
                          <Badge variant="outline">Pending</Badge>
                        </div>
                        <div className="flex items-center justify-between">
                          <span className="text-sm">Column Structure</span>
                          <Badge variant="outline">Pending</Badge>
                        </div>
                        <div className="flex items-center justify-between">
                          <span className="text-sm">Data Completeness</span>
                          <Badge variant="outline">Pending</Badge>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Factor Analysis Tab */}
          <TabsContent value="factors" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <Card className="lg:col-span-2">
                <CardHeader>
                  <CardTitle>Factor Loadings Matrix</CardTitle>
                  <CardDescription>Asset exposures to macroeconomic factors</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={400}>
                    <BarChart data={mockAssetAllocation.slice(0, 8)}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                      <YAxis />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="weight" fill="#4395C8" name="Portfolio Weight" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Factor Sensitivity</CardTitle>
                  <CardDescription>Adjust factor exposure sensitivity</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="space-y-2">
                    <Label>Sensitivity Multiplier: {factorSensitivity[0].toFixed(1)}x</Label>
                    <Slider
                      value={factorSensitivity}
                      onValueChange={setFactorSensitivity}
                      max={2}
                      min={0.5}
                      step={0.1}
                      className="w-full"
                    />
                  </div>

                  <div className="space-y-4">
                    {mockFactorData.map((factor, index) => (
                      <div key={factor.name} className="space-y-2">
                        <div className="flex justify-between">
                          <span className="text-sm font-medium">{factor.name}</span>
                          <span className="text-sm text-muted-foreground">
                            {(factor.allocation * factorSensitivity[0]).toFixed(1)}%
                          </span>
                        </div>
                        <div className="w-full bg-secondary rounded-full h-2">
                          <div
                            className="h-2 rounded-full"
                            style={{
                              width: `${factor.allocation * factorSensitivity[0]}%`,
                              backgroundColor: COLORS[index]
                            }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>

            <Card>
              <CardHeader>
                <CardTitle>Factor Returns Time Series</CardTitle>
                <CardDescription>Historical factor performance</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={mockPerformanceData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="period" />
                    <YAxis />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend />
                    <Line type="monotone" dataKey="systematic" stroke="#4395C8" strokeWidth={2} name="Systematic" />
                    <Line type="monotone" dataKey="idiosyncratic" stroke="#0B4A72" strokeWidth={2} name="Idiosyncratic" />
                    <Line type="monotone" dataKey="total" stroke="#12314A" strokeWidth={2} name="Total" />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Asset Allocation Tab */}
          <TabsContent value="allocation" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>BAI Funds Asset Allocation</CardTitle>
                <CardDescription>Current portfolio allocation and expected returns</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-border">
                        <th className="text-left p-2">Asset Class</th>
                        <th className="text-right p-2">Weight</th>
                        <th className="text-right p-2">Beta</th>
                        <th className="text-right p-2">Alpha</th>
                        <th className="text-right p-2">Total Return</th>
                      </tr>
                    </thead>
                    <tbody>
                      {mockAssetAllocation.map((asset, index) => (
                        <tr key={asset.name} className="border-b border-border/50">
                          <td className="p-2 font-medium">{asset.name}</td>
                          <td className="text-right p-2">{(asset.weight * 100).toFixed(1)}%</td>
                          <td className="text-right p-2">{(asset.beta * 100).toFixed(1)}%</td>
                          <td className="text-right p-2">{(asset.alpha * 100).toFixed(1)}%</td>
                          <td className="text-right p-2 font-medium">{(asset.total * 100).toFixed(1)}%</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>Asset Allocation Breakdown</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <RechartsPieChart>
                      <Pie
                        data={mockAssetAllocation.slice(0, 8)}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, weight }) => `${name.split(' ')[0]} ${(weight * 100).toFixed(0)}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="weight"
                      >
                        {mockAssetAllocation.slice(0, 8).map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </RechartsPieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Expected Return Components</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <AreaChart data={mockAssetAllocation.slice(0, 6)}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                      <YAxis />
                      <Tooltip content={<CustomTooltip />} />
                      <Area type="monotone" dataKey="beta" stackId="1" stroke="#4395C8" fill="#4395C8" />
                      <Area type="monotone" dataKey="alpha" stackId="1" stroke="#0B4A72" fill="#0B4A72" />
                    </AreaChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Risk Metrics Tab */}
          <TabsContent value="risk" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {mockRiskMetrics.map((metric, index) => (
                <Card key={metric.metric}>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm font-medium">{metric.metric}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">{metric.value}</div>
                    <p className={`text-xs ${metric.change.startsWith('+') ? 'text-green-600' : 'text-red-600'}`}>
                      {metric.change} from last period
                    </p>
                  </CardContent>
                </Card>
              ))}
            </div>

            <Card>
              <CardHeader>
                <CardTitle>Risk Decomposition</CardTitle>
                <CardDescription>Systematic vs Idiosyncratic risk components</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <BarChart data={mockAssetAllocation.slice(0, 8)}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="beta" fill="#4395C8" name="Systematic Risk" />
                    <Bar dataKey="alpha" fill="#0B4A72" name="Idiosyncratic Risk" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Performance Tab */}
          <TabsContent value="performance" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Performance Attribution</CardTitle>
                <CardDescription>Historical performance breakdown by systematic and idiosyncratic components</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <BarChart data={mockPerformanceData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="period" />
                    <YAxis />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend />
                    <Bar dataKey="systematic" stackId="a" fill="#4395C8" name="Systematic Return" />
                    <Bar dataKey="idiosyncratic" stackId="a" fill="#0B4A72" name="Idiosyncratic Return" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>Rolling Performance</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={mockPerformanceData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="period" />
                      <YAxis />
                      <Tooltip content={<CustomTooltip />} />
                      <Legend />
                      <Line type="monotone" dataKey="total" stroke="#4395C8" strokeWidth={3} name="Total Return" />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Performance Summary</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <span className="text-sm font-medium">5-Year Average Return</span>
                      <span className="text-lg font-bold">6.2%</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm font-medium">Systematic Component</span>
                      <span className="text-lg">4.6%</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm font-medium">Alpha Component</span>
                      <span className="text-lg">1.6%</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm font-medium">Information Ratio</span>
                      <span className="text-lg">0.42</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  )
}

export default App

